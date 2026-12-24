#pragma once
#include <algorithm>
#include <string>
#include <cstdint>
#include <cmath>
#include "types.h"

namespace levoit
{

    // Format minutes into human-readable string (e.g., 502 -> "8h 22min").
    static inline std::string format_duration_minutes(uint16_t minutes)
    {
      if (minutes == 0)
        return "Off";

      const uint16_t hours = minutes / 60;
      const uint16_t mins = minutes % 60;

      if (hours > 0)
        return std::to_string(hours) + "h " + std::to_string(mins) + " min";

      return std::to_string(mins) + " min";
    }

    static inline std::string format_duration_seconds(uint16_t seconds)
    {
      if (seconds == 0)
        return "Off";

      const uint16_t mins = seconds / 60;
      const uint16_t secs = seconds % 60;

      if (mins > 0)
        return std::to_string(mins) + " min " + std::to_string(secs) + "s";

      return std::to_string(secs) + "s";
    }

    // Raw room size per m². The MCU counts it down in seconds at high speed, so
    // each model has its own factor (LEVOIT_UART.md, "Room Size Encoding").
    static inline float room_size_factor(ModelType model)
    {
      switch (model)
      {
      case ModelType::CORE200S:
      case ModelType::CORE300S:
      case ModelType::CORE400S:
        return 10.764f * 3.15f;
      case ModelType::VITAL100S:
        return 10.764f * 1.32f;
      case ModelType::SPROUT:
        return 10.764f * 1.89f;
      default: // Core 600S, Vital 200S
        return 10.764f * 1.3f;
      }
    }

    static inline uint32_t encode_room_size_raw(ModelType model, float m2)
    {
      // The app starts at 100 sq ft, a little above the 9 m² of the entities
      return static_cast<uint32_t>(std::round(std::max(m2, 100.0f / 10.764f) * room_size_factor(model)));
    }

    static inline float decode_room_size_m2(ModelType model, uint32_t raw)
    {
      return static_cast<float>(raw) / room_size_factor(model);
    }

    // The app's largest size is not a whole m²: 58.54 is the limit of 58
    static inline float limit_room_size(float m2, float max)
    {
      return m2 > max && m2 < max + 1.0f ? max : m2;
    }

    // Number entities send whole numbers, except these in hours: the Eleva quiet
    // window (21.5 = 21:30) and the Superior timer (1.75 = 1 h 45 min).
    static inline float number_command_value(ModelType model, NumberType type, float value)
    {
      const bool hours = type == NumberType::QUIET_START || type == NumberType::QUIET_END ||
                         (type == NumberType::TIMER && model == ModelType::SUPERIOR6000S);
      return hours ? value : static_cast<float>(static_cast<uint32_t>(value));
    }

} // namespace levoit
