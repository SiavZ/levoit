"""Turn the real LevoitFan entity on against a fake MCU and check the frames it sends.

fan/levoit_fan.cpp is ESPHome glue, which the g++ tests in tests/host cannot
reach. This builds fan-host.yaml for the ESPHome host platform, once per model,
and plays the MCU on a pseudo terminal with captured status frames.

Uses the `esphome` on PATH, or the program in $ESPHOME. Builds in a temporary
folder; set ESPHOME_DATA_DIR to keep the build for the next run.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import re
import pty
import select
import subprocess
import sys
import tempfile
import time
import tty

CONFIG = Path(__file__).resolve().with_name('fan-host.yaml')
POWER_ON = ('02 00 50 00 01 01 01', '01 00 A0 00 01')
SET_LEVEL = ('02 03 55 00 01 01', '02 33 55 00 01 01', '01 60 A2 00')  # Vital and Sprout, Superior, Core and Classic
MANUAL = ('02 02 55 00 01 01 00', '02 32 55 00 01 01 01', '01 E0 A5 00 00')  # Vital, Superior, Core

# Baud rate, then the captured "on" and "off" status
MODELS = {
    # devices/Levoit Uart Communication.xlsx, sheet "Vital 200s", rows 80 and 77; off: level FF
    'VITAL200S': (115200,
        'A5 22 CC 6C 00 AA 02 00 55 00 00 01 01 01 03 05 00 01 02 01 01 03 01 00 04 01 03 05 01 03 06 01 01 07 01 01 08 01 00 09 01 02 0A 01 54 0B 02 1A 00 0E 01 00 0F 01 00 10 02 00 00 11 02 00 00 12 01 01 13 01 00 16 01 00 17 01 00 18 01 00 19 01 01 1A 02 05 00 1B 01 03 1C 01 01 1D 02 2D 00 1E 01 01 20 02 E0 01 1F 01 05 21 01 01 22 01 02 23 01 01',
        'A5 22 E1 6C 00 A7 02 00 55 00 00 01 01 01 03 05 00 01 02 01 00 03 01 00 04 01 FF 05 01 01 06 01 00 07 01 01 08 01 00 09 01 01 0A 01 5B 0B 02 0B 00 0E 01 00 0F 01 00 10 02 00 00 11 02 00 00 12 01 00 13 01 00 16 01 00 17 01 00 18 01 00 19 01 01 1A 02 05 00 1B 01 03 1C 01 01 1D 02 2D 00 1E 01 01 20 02 E0 01 1F 01 05 21 01 01 22 01 02 23 01 01'),
    # devices/levoit-sprout/uart/uart_dumps, 7.071 and 5.075 (the dump shows no header bytes); off: level FF
    'SPROUT': (115200,
        'A5 22 10 59 00 A8 02 00 55 00 00 01 01 01 03 05 00 01 02 01 01 03 01 00 04 01 02 05 01 02 06 01 00 07 01 01 08 01 00 09 01 01 0B 02 0E 06 0C 02 BC 04 0D 02 D0 07 0E 01 00 0F 01 02 10 02 A7 04 11 02 00 00 12 01 01 16 01 00 24 04 00 64 AC 0D 25 06 00 01 AC 0D 00 1E 26 01 00 27 02 00 00',
        'A5 22 11 59 00 58 02 00 55 00 00 01 01 01 03 05 00 01 02 01 00 03 01 00 04 01 FF 05 01 02 06 01 00 07 01 01 08 01 00 09 01 01 0B 02 00 00 0C 02 00 00 0D 02 00 00 0E 01 00 0F 01 00 10 02 A7 04 11 02 00 00 12 01 01 16 01 00 24 04 00 64 AC 0D 25 06 00 01 AC 0D 00 1E 26 01 00 27 02 00 00'),
    # devices/levoit-core300s/uart/status_32_40.txt, 216.110 and 189.370; off keeps the level
    'CORE300S': (115200,
        'A5 22 D8 17 00 63 01 32 40 00 00 00 01 01 00 03 00 64 01 03 00 01 05 00 00 00 00 00 00',
        'A5 22 D4 17 00 D6 01 32 40 00 00 00 01 00 00 01 00 00 01 FF 00 01 01 00 00 00 00 00 00'),
    # devices/levoit-core600s/uart/core600s_dump.txt, 23.641 and 17.669; off: level FF
    'CORE600S': (115200,
        'A5 22 0A 1C 00 0A 01 40 41 00 01 00 02 01 00 01 01 00 64 01 00 04 D4 00 00 02 2E 10 00 00 01 01 00 01',
        'A5 22 09 1C 00 72 01 40 41 00 01 00 02 00 00 FF 01 00 00 01 00 04 D4 00 00 02 2E 10 00 00 01 01 00 01'),
    # devices/levoit-classic-300s/uart/session12.txt, 13.719 and 73.744; off in Manual keeps the level
    'CLASSIC300S': (9600,
        'A5 02 58 14 00 20 01 85 40 00 19 00 01 01 00 00 00 64 01 35 33 18 01 05 00 00',
        'A5 02 59 14 00 21 01 85 40 00 19 00 01 00 00 00 00 64 00 35 33 18 01 05 00 00'),
    # devices/levoit-superior-6000s/uart/power.txt, sequence EC and EF; off: level 0
    'SUPERIOR6000S': (115200,
        'A5 22 EC 5D 00 06 02 30 55 00 00 01 01 01 03 09 00 01 02 01 01 03 01 00 04 01 00 05 02 01 01 06 01 01 07 01 01 08 01 2D 09 01 3A 0A 01 11 0B 01 01 0C 01 01 11 01 00 13 01 01 14 05 20 1C 00 02 01 15 01 01 16 01 78 17 01 62 18 01 00 1E 02 AC 00 1F 01 00 20 01 00 21 01 01 27 04 00 00 00 00 2C 01 3A',
        'A5 22 EF 5D 00 0B 02 30 55 00 00 01 01 01 03 09 00 01 02 01 00 03 01 00 04 01 00 05 02 01 00 06 01 01 07 01 00 08 01 2D 09 01 38 0A 01 11 0B 01 01 0C 01 00 11 01 00 13 01 01 14 05 20 1C 00 02 01 15 01 01 16 01 78 17 01 62 18 01 00 1E 02 AC 00 1F 01 00 20 01 00 21 01 01 27 04 00 00 00 00 2C 01 38'),
    # devices/levoit-core200s/uart/filter_reset.txt, 8.596, and startup.txt, 10.625 (off right after its start: level 0)
    'CORE200S': (115200,
        'A5 22 00 10 00 12 01 60 40 00 0B 00 02 01 00 02 64 01 00 00 00 00',
        'A5 22 00 10 00 16 01 60 40 00 0B 00 02 00 00 00 64 00 00 00 00 00'),
}

# Model, speed to turn on at (0: plain turn-on), expected frames, restarted before the turn-on
CASES = [
    ('VITAL200S', 4, 'power+level', False),      # FF is no level: ran at 3, on at 100 % sends level 4
    ('VITAL200S', 3, 'power+level', False),      # so does on at the speed last seen
    ('VITAL200S', 0, 'power', False),
    ('SPROUT', 2, 'power+level', False),
    ('CORE600S', 4, 'power+level', False),
    ('CORE600S', 1, 'power+level', False),
    ('CORE300S', 1, 'power', False),             # reports this level while off
    ('CORE300S', 3, 'power+level', False),
    ('CLASSIC300S', 5, 'power', False),          # reports this level while off
    ('CLASSIC300S', 7, 'power+level', False),
    ('CLASSIC300S', 0, 'power', False),
    ('SUPERIOR6000S', 1, 'power+level', False),  # level 0 in the off report is no level
    ('SUPERIOR6000S', 0, 'power', False),
    ('CORE200S', 1, 'power+level', False),
    # Before the first status the level is unknown too: on at the restored speed sends it, and
    # "Manual", because the preset is not restored
    ('VITAL200S', 3, 'power+level+manual', True),
    ('VITAL200S', 0, 'power', True),
    ('CORE300S', 1, 'power+level+manual', True),
    ('CLASSIC300S', 5, 'power+level+level', True),  # "Manual" is the level frame here, so it goes out twice
    ('SUPERIOR6000S', 1, 'power+level+manual', True),
    ('CORE200S', 1, 'power+level+manual', True),
]


def build(model, data_dir):
    """Return the program, or None after printing the end of the build log."""
    result = subprocess.run([os.environ.get('ESPHOME', 'esphome'), '-s', 'model', model, '-s', 'baud', str(MODELS[model][0]),
                             'compile', str(CONFIG)], env={**os.environ, 'ESPHOME_DATA_DIR': data_dir},
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace')
    if result.returncode == 0:
        return Path(data_dir, 'build', 'fan-host', '.pioenvs', 'fan-host', 'program')
    print(f'FAIL  {model}  build failed:', *result.stdout.splitlines()[-40:], sep='\n')


def turn_on(program, speed, home, statuses, stop_cleanly):
    """Run the program, send it the statuses, return the commands it sent after them (None: it stopped by itself)."""
    mcu, port = pty.openpty()
    tty.setraw(port)
    with open(Path(home, 'log'), 'w') as log:
        process = subprocess.Popen([program], stdout=log, stderr=subprocess.STDOUT,
                                   env={**os.environ, 'HOME': home, 'ESPHOME_PREFDIR': home, 'PTY': os.ttyname(port), 'CASE': str(speed)})
    start = time.monotonic()
    # Not synchronised with the program, and need not be: the pseudo terminal keeps what is written before
    # the program opens it, so both statuses are read before its turn-on, 3 s after its own start
    statuses = [(start + 1 + 0.6 * i, status) for i, status in enumerate(statuses)]  # fan-host.yaml turns on at 3 s
    end = start + 60  # a busy machine can take many seconds to start the program
    received, commands, powered = b'', [], False
    while time.monotonic() < end and process.poll() is None:
        if statuses and time.monotonic() > statuses[0][0]:
            os.write(mcu, bytes.fromhex(statuses.pop(0)[1]))
        if select.select([mcu], [], [], 0.05)[0]:
            received += os.read(mcu, 4096)
        while len(received) >= 6 and len(received) >= 6 + received[3]:
            frame, received = received[:6 + received[3]], received[6 + received[3]:]
            if frame[1] == 0x22 and not statuses:
                commands.append(frame[6:].hex(' ').upper())
                if commands[-1] in POWER_ON and not powered:
                    powered, end = True, time.monotonic() + 4
    if process.poll() is not None:
        commands = None
    elif stop_cleanly:
        process.terminate()  # saves the fan state
    else:
        process.kill()
    process.wait(20)
    os.close(mcu)
    os.close(port)
    return commands


def run_case(program, model, speed, expected, restart):
    """Return whether the case passed, and its report."""
    with tempfile.TemporaryDirectory() as home:  # holds the saved fan state
        commands = turn_on(program, speed, home, MODELS[model][1:], restart)
        if restart and commands is not None:
            commands = turn_on(program, speed, home, [], False)
        log = Path(home, 'log').read_text(errors='replace')
    if commands is None:
        return False, f'FAIL  {model}  the program stopped by itself\n' + log[-3000:]
    # Other frames (the Wi-Fi light the component sets by itself) are shown, not judged
    power = [c for c in commands if c in POWER_ON]
    level = [c for c in commands if c.startswith(SET_LEVEL)]
    manual = [c for c in commands if c in MANUAL]
    ok = (len(power) == 1 and len(level) == expected.count('level') and all(int(c[-2:], 16) == speed for c in level)
          and len(manual) == expected.count('manual'))
    if restart:  # the second run must start from the saved state, or the case shows nothing about a restart
        restored = re.findall(r'restored speed (\d+)', log)
        ok = ok and (restored == [str(speed)] if speed else restored not in ([], ['0']))
        expected += f', restored speed {restored}'
    report = (f"{'PASS' if ok else 'FAIL'}  {model}  on{f' at {speed}' if speed else ''}{' after a restart' if restart else ''}"
              f"  expected {expected}  sent {' / '.join(commands) or 'nothing'}")
    return ok, report if ok else report + '\n' + log[-3000:]


def main():
    failed = False
    with tempfile.TemporaryDirectory() as temp, ThreadPoolExecutor() as pool:
        # One model after the other: they share a build folder, so only main.cpp is compiled again
        for model in MODELS:
            program = build(model, os.environ.get('ESPHOME_DATA_DIR', temp))
            if not program:
                failed = True
                continue
            for ok, report in pool.map(lambda case: run_case(program, *case), [c for c in CASES if c[0] == model]):
                print(report, flush=True)
                failed |= not ok
    return failed


if __name__ == '__main__':
    sys.exit(main())
