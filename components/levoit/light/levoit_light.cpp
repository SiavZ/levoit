#include "levoit_light.h"
#include "../levoit.h"
#include "../types.h"
#include "../esphome_ns.h"
#include "esphome/core/log.h"
#include "esphome/core/version.h"
#include <algorithm>

namespace esphome {
namespace levoit_component {

static const char *const TAG = "levoit.light";
static constexpr float SPROUT_MIN_MIREDS = 1000000.0f / 3500.0f;
static constexpr float SPROUT_MAX_MIREDS = 1000000.0f / 2000.0f;

void LevoitSproutLight::setup_state(light::LightState *state) {
  state_ = state;
  effects_[0] = new LevoitSproutBreathingEffect("Breathing", &breathing_active_);
#if ESPHOME_VERSION_CODE >= VERSION_CODE(2026, 11, 0)
  // 2026.11 replaced add_effects(std::initializer_list) with (pointer, count).
  // 2026.12 declares it only with USE_LIGHT_EFFECTS, set in light/__init__.py.
  state->add_effects(effects_, 1);
#else
  state->add_effects({effects_[0]});
#endif
}

light::LightTraits LevoitSproutLight::get_traits() {
  auto traits = light::LightTraits();
  // COLOR_TEMPERATURE mode gives HA both a brightness slider and a color temp slider.
  // Range: 2000K (warm) to 3500K (cool)
  traits.set_supported_color_modes({light::ColorMode::COLOR_TEMPERATURE});
  traits.set_min_mireds(SPROUT_MIN_MIREDS);
  traits.set_max_mireds(SPROUT_MAX_MIREDS);
  return traits;
}

void LevoitSproutLight::write_state(light::LightState *state) {
  if (publishing_) {
    publishing_ = false;  // consume — this write was triggered by apply_from_mcu, not HA
    return;
  }
  if (parent_ == nullptr) return;
  if (!synced_) {
    // ESPHome writes "off" at startup, before the first status brings the light's state
    ESP_LOGD(TAG, "LED: no status yet, nothing sent");
    return;
  }
  bool is_on = state->current_values.is_on();
  // get_color_temperature() returns mireds directly (same value ESPHome logs)
  float ct_mireds = state->current_values.get_color_temperature();
  float white_brightness = state->current_values.get_brightness();

  // brightness: 0.0–1.0 → 0–100 pct (uint8)
  uint8_t bri_pct = static_cast<uint8_t>(white_brightness * 100.0f + 0.5f);
  if (bri_pct > 100) bri_pct = 100;

  // color temp: mireds → Kelvin, clamped to device range 2000–3500K
  if (ct_mireds < SPROUT_MIN_MIREDS) ct_mireds = SPROUT_MIN_MIREDS;
  if (ct_mireds > SPROUT_MAX_MIREDS) ct_mireds = SPROUT_MAX_MIREDS;
  uint16_t ct_k = static_cast<uint16_t>(1000000.0f / ct_mireds + 0.5f);

  if (!is_on) {
    ESP_LOGD(TAG, "LED off");
    // With the values: the last step of a fade left a brightness of 0
    parent_->sendSproutLightDirect(false, false, bri_pct, ct_k);
  } else if (breathing_active_) {
    ESP_LOGD(TAG, "LED breathing: bri_pct=%u ct_k=%u", bri_pct, ct_k);
    parent_->sendSproutLightDirect(true, true, bri_pct, ct_k);
  } else {
    ESP_LOGD(TAG, "LED nightlight: bri_pct=%u ct_k=%u", bri_pct, ct_k);
    parent_->sendSproutLightDirect(true, false, bri_pct, ct_k);
  }
}

void LevoitSproutLight::apply_from_mcu(bool on, float brightness, float color_temp, bool breathing) {
  if (state_ == nullptr) return;
  // Don't override HA's in-flight transition with stale MCU status. Before the
  // first status the only transition is ESPHome's own "off" at startup
  if (synced_ && state_->is_transformer_active()) return;

  // MCU turned on from device button: bri=0 means ESP must supply last known settings
  if (on && brightness < 0.01f && !breathing && parent_ != nullptr) {
    uint8_t bri_pct = parent_->get_pending_led_bri();
    if (bri_pct < 1) bri_pct = 50;
    parent_->sendSproutLightDirect(true, false, bri_pct, parent_->get_pending_led_ct());
    brightness = bri_pct / 100.0f;
  }

  publishing_ = true;
  auto call = state_->make_call();
  call.set_transition_length(0);
  if (!on) {
    call.set_state(false);
  } else {
    call.set_state(true);
    call.set_brightness(brightness);
    // The effect, and the CT of the steady light, are write-only: syncing them back from MCU causes feedback loops.
  }
  if ((!synced_ || breathing) && brightness > 0.0f && color_temp > 0.0f) {
    // The first status also brings what the next "on" sends, as nothing was sent yet.
    // Breathing has its own CT, and a number may have started it: "off" sends both back
    call.set_brightness(brightness);
    call.set_color_temperature(1000000.0f / color_temp);
  }
  synced_ = true;
  call.perform();
  // publishing_ is reset inside write_state when the perform()-triggered call arrives
}

light::LightTraits LevoitNightlight::get_traits() {
  auto traits = light::LightTraits();
  traits.set_supported_color_modes({light::ColorMode::RGB});
  return traits;
}

static uint8_t to_byte_(float value) {
  if (!(value > 0.0f)) return 0;
  if (value >= 1.0f) return 255;
  return static_cast<uint8_t>(value * 255.0f + 0.5f);
}

void LevoitNightlight::write_state(light::LightState *state) {
  if (parent_ == nullptr) return;
  if (!reported_) return;  // ESPHome's "off" at startup would also clear the colour
  // During a transition ESPHome writes every loop; send the end value only.
  if (state->is_transformer_active()) return;
  const auto &values = state->current_values;
  const bool on = values.is_on();
  const float brightness = values.get_brightness() * values.get_color_brightness();
  const uint8_t red = to_byte_(values.get_red() * brightness);
  const uint8_t green = to_byte_(values.get_green() * brightness);
  const uint8_t blue = to_byte_(values.get_blue() * brightness);
  // Nothing to send when the light only shows what the MCU reported
  if (on == reported_on_ &&
      (!on || (red == reported_rgb_[0] && green == reported_rgb_[1] && blue == reported_rgb_[2])))
    return;
  ESP_LOGD(TAG, "Night light %s: %02X %02X %02X", on ? "on" : "off", red, green, blue);
  parent_->send_nightlight_color(on, red, green, blue);
}

void LevoitNightlight::apply_from_mcu(bool on, uint8_t red, uint8_t green, uint8_t blue) {
  const bool first = !reported_;
  reported_ = true;
  reported_on_ = on;
  reported_rgb_[0] = red;
  reported_rgb_[1] = green;
  reported_rgb_[2] = blue;
  if (state_ == nullptr) return;
  // The first status also ends the transition of ESPHome's "off" at startup
  if (!first && state_->is_transformer_active()) return;
  auto call = state_->make_call();
  call.set_transition_length(0);
  call.set_state(on);
  const uint8_t peak = std::max(red, std::max(green, blue));
  if (peak > 0) {
    call.set_brightness(peak / 255.0f);
    call.set_rgb(red / float(peak), green / float(peak), blue / float(peak));
  }
  call.perform();
}

}  // namespace levoit_component
}  // namespace esphome
