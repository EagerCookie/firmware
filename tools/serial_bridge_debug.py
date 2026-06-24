#!/usr/bin/env python3
"""
Отладочный скрипт для тестирования режима MESH_BRIDGE SerialModule.

Подключается к ESP32 через USB-UART адаптер, эмулирует виртуальный узел mesh-сети.
Реализует фрейминг-протокол: [0xAA] [2 байта длины BE] [MeshPacket protobuf].

Режимы работы:
  --listen          Только приём и отображение пакетов от ESP32
  --send-*          Отправить пакет заданного типа и выйти
  --chat            Интерактивный режим: приём + отправка вручную

Требования:
  pip install pyserial meshtastic

Примеры:
  python serial_bridge_debug.py COM3 921600 --listen
  python serial_bridge_debug.py COM3 921600 --send-text "Hello Mesh!"
  python serial_bridge_debug.py COM3 921600 --send-position 55.7558 37.6173
  python serial_bridge_debug.py COM3 921600 --chat
"""

import sys
import struct
import time
import argparse
from typing import Optional

import serial
from meshtastic.protobuf.mesh_pb2 import MeshPacket, Position, User
from meshtastic.protobuf.telemetry_pb2 import Telemetry

# -- Константы --
START_MARKER = 0xAA
MAX_PACKET_SIZE = 512

# Идентификатор виртуальной ноды (эмулятор)
VIRTUAL_NODE_ID = 0xDEADBEEF

# Broadcast
NODENUM_BROADCAST = 0xFFFFFFFF

# Protobuf: поле 'from' зарезервировано в Python, доступ через getattr/setattr
def mp_get_from(mp: MeshPacket) -> int:
    return getattr(mp, 'from')


def mp_set_from(mp: MeshPacket, value: int):
    setattr(mp, 'from', value)


# Короткие имена portnum'ов
PORTNUM_NAMES = {
    0: "UNKNOWN_APP", 1: "TEXT_MESSAGE_APP", 2: "REMOTE_HARDWARE_APP",
    3: "POSITION_APP", 4: "NODEINFO_APP", 5: "ROUTING_APP",
    6: "ADMIN_APP", 7: "TEXT_MESSAGE_COMPRESSED_APP", 8: "WAYPOINT_APP",
    9: "AUDIO_APP", 10: "DETECTION_SENSOR_APP",
    32: "REPLY_APP", 33: "IP_TUNNEL_APP",
    64: "SERIAL_APP", 65: "STORE_FORWARD_APP", 66: "RANGE_TEST_APP",
    67: "TELEMETRY_APP", 68: "ZPS_APP", 69: "SIMULATOR_APP",
    70: "TRACEROUTE_APP", 71: "NEIGHBORINFO_APP", 72: "ATAK_APP",
    73: "MAP_REPORT_APP", 74: "POWER_APP",
}

TRANSPORT_NAMES = {
    0: "INTERNAL", 1: "LORA", 2: "LORA_ALT1", 3: "LORA_ALT2",
    4: "LORA_ALT3", 5: "MQTT", 6: "UDP", 7: "API", 8: "SERIAL_BRIDGE",
}


# -- Фрейминг --
def make_frame(packet_bytes: bytes) -> bytes:
    length = len(packet_bytes)
    if length > MAX_PACKET_SIZE:
        raise ValueError(f"Packet too large: {length} > {MAX_PACKET_SIZE}")
    return struct.pack("!BH", START_MARKER, length) + packet_bytes


class FrameReader:
    WAIT_MARKER = 0
    WAIT_LENGTH = 1
    WAIT_DATA = 2

    def __init__(self):
        self.state = self.WAIT_MARKER
        self.buffer = bytearray()
        self.expected_len = 0

    def feed(self, data: bytes) -> list[bytes]:
        frames: list[bytes] = []
        for byte in data:
            if self.state == self.WAIT_MARKER:
                if byte == START_MARKER:
                    self.state = self.WAIT_LENGTH
                    self.buffer = bytearray()
            elif self.state == self.WAIT_LENGTH:
                self.buffer.append(byte)
                if len(self.buffer) == 2:
                    self.expected_len = (self.buffer[0] << 8) | self.buffer[1]
                    if self.expected_len == 0 or self.expected_len > MAX_PACKET_SIZE:
                        self.state = self.WAIT_MARKER
                        self.buffer = bytearray()
                    else:
                        self.state = self.WAIT_DATA
                        self.buffer = bytearray()
            elif self.state == self.WAIT_DATA:
                self.buffer.append(byte)
                if len(self.buffer) >= self.expected_len:
                    frames.append(bytes(self.buffer[:self.expected_len]))
                    self.state = self.WAIT_MARKER
                    self.buffer = bytearray()
        return frames


# -- Отображение --
_packet_counter = 0


def _ts() -> str:
    return time.strftime("%H:%M:%S")


def _pn_name(pn: int) -> str:
    return PORTNUM_NAMES.get(pn, f"portnum={pn}")


def _tr_name(tm: int) -> str:
    return TRANSPORT_NAMES.get(tm, str(tm))


def _node_str(n: int) -> str:
    if n == 0:
        return "0x00000000 (unset)"
    if n == NODENUM_BROADCAST:
        return "0xFFFFFFFF (broadcast)"
    return f"0x{n:08X}"


def display_packet(payload: bytes, direction: str, verbose: bool):
    global _packet_counter
    _packet_counter += 1
    ts = _ts()

    try:
        mp = MeshPacket()
        mp.ParseFromString(payload)

        variant = "?"
        payload_info = ""

        if mp.HasField('encrypted'):
            variant = "ENCRYPTED"
            payload_info = f"size={len(mp.encrypted)}B"
        elif mp.HasField('decoded'):
            variant = "DECODED"
            pn = mp.decoded.portnum
            pn_name = _pn_name(pn)
            payload_info = f"portnum={pn} [{pn_name}], size={len(mp.decoded.payload)}B"

            if pn == 1:  # TEXT_MESSAGE_APP
                try:
                    text = mp.decoded.payload.decode("utf-8", errors="replace")
                    payload_info += f"\n           text: '{text.strip()}'"
                except Exception:
                    pass
            elif pn == 3:  # POSITION_APP
                try:
                    pos = Position()
                    pos.ParseFromString(mp.decoded.payload)
                    lat = pos.latitude_i / 1e7
                    lon = pos.longitude_i / 1e7
                    alt = pos.altitude / 1000.0 if pos.altitude else 0
                    payload_info += f"\n           lat={lat:.5f} lon={lon:.5f} alt={alt:.1f}m"
                except Exception:
                    pass
            elif pn == 4:  # NODEINFO_APP
                try:
                    user = User()
                    user.ParseFromString(mp.decoded.payload)
                    payload_info += f"\n           id='{user.id}' long='{user.long_name}' short='{user.short_name}'"
                except Exception:
                    pass
            elif pn == 67:  # TELEMETRY_APP
                try:
                    tel = Telemetry()
                    tel.ParseFromString(mp.decoded.payload)
                    parts = []
                    if tel.HasField('device_metrics'):
                        dm = tel.device_metrics
                        if dm.battery_level:
                            parts.append(f"bat={dm.battery_level}%")
                        if dm.voltage:
                            parts.append(f"voltage={dm.voltage:.2f}V")
                    if tel.HasField('environment_metrics'):
                        em = tel.environment_metrics
                        if em.temperature:
                            parts.append(f"temp={em.temperature:.1f}C")
                        if em.relative_humidity:
                            parts.append(f"hum={em.relative_humidity:.1f}%")
                    if parts:
                        payload_info += f"\n           " + " ".join(parts)
                except Exception:
                    pass

        tm = _tr_name(mp.transport_mechanism)
        to_node = _node_str(mp.to)
        from_id = mp_get_from(mp)
        from_node = _node_str(from_id)

        print(f"\n{'='*60}")
        print(f"[{ts}] [{direction}] #{_packet_counter}  id=0x{mp.id:08X}")
        print(f"  from:  {from_node}")
        print(f"  to:    {to_node}")
        print(f"  type:  {variant}  {payload_info}")
        print(f"  hops:  {mp.hop_limit} (start={mp.hop_start})  want_ack={mp.want_ack}")
        print(f"  chan:  {mp.channel}  transport: {mp.transport_mechanism} [{tm}]")
        if mp.rx_snr or mp.rx_rssi:
            print(f"  radio: snr={mp.rx_snr} rssi={mp.rx_rssi}")

        if verbose and mp.HasField('encrypted'):
            enc = mp.encrypted
            print(f"  encrypted ({len(enc)}B):")
            for i in range(0, min(len(enc), 64), 16):
                hex_str = " ".join(f"{b:02x}" for b in enc[i:i + 16])
                print(f"    {i:04x}: {hex_str}")

    except Exception as e:
        print(f"\n{'='*60}")
        print(f"[{ts}] [{direction}] #{_packet_counter}  [!] DECODE ERROR ({len(payload)}B): {e}")
        if verbose:
            for i in range(0, min(len(payload), 64), 16):
                hex_str = " ".join(f"{b:02x}" for b in payload[i:i + 16])
                print(f"    {i:04x}: {hex_str}")


# -- Контекст сессии --
class Session:
    """Состояние эмулируемого узла."""

    def __init__(self, from_node: int, to_node: int):
        self.from_node = from_node
        self.to_node = to_node
        self.packet_id_base = int(time.time() * 1000) & 0xFFFFFFFF

    def next_id(self) -> int:
        self.packet_id_base = (self.packet_id_base + 1) & 0xFFFFFFFF
        return self.packet_id_base

    def make_packet(self, portnum: int, payload: bytes,
                    want_ack: bool = False, hop_limit: int = 3) -> MeshPacket:
        mp = MeshPacket()
        mp.id = self.next_id()
        mp_set_from(mp, self.from_node)
        mp.to = self.to_node
        mp.decoded.portnum = portnum
        mp.decoded.payload = payload
        mp.decoded.want_response = False
        mp.hop_limit = hop_limit
        mp.want_ack = want_ack
        return mp

    def send_frame(self, ser: serial.Serial, mp: MeshPacket, label: str):
        payload = mp.SerializeToString()
        frame = make_frame(payload)
        ser.write(frame)
        print(f"\n[TX] {label}  id=0x{mp.id:08X}"
              f"  from={_node_str(self.from_node)}  to={_node_str(mp.to)}")
        print(f"     frame={len(frame)}B  payload={len(payload)}B")


# -- Шаблоны отправки --
def cmd_send_text(sess: Session, ser: serial.Serial, text: str):
    mp = sess.make_packet(1, text.encode("utf-8"))
    sess.send_frame(ser, mp, f"TEXT: '{text}'")


def cmd_send_position(sess: Session, ser: serial.Serial, lat: float, lon: float,
                      alt: float = 0.0):
    pos = Position()
    pos.latitude_i = int(lat * 1e7)
    pos.longitude_i = int(lon * 1e7)
    pos.altitude = int(alt * 1000)
    pos.time = int(time.time())
    pos.location_source = 0

    mp = sess.make_packet(3, pos.SerializeToString())
    sess.send_frame(ser, mp, f"POS: lat={lat:.5f} lon={lon:.5f} alt={alt:.0f}m")


def cmd_send_telemetry(sess: Session, ser: serial.Serial, **kwargs):
    tel = Telemetry()
    has_env = False
    has_dev = False

    if 'temp' in kwargs:
        tel.environment_metrics.temperature = kwargs['temp']
        has_env = True
    if 'hum' in kwargs:
        tel.environment_metrics.relative_humidity = kwargs['hum']
        has_env = True
    if 'bat' in kwargs:
        tel.device_metrics.battery_level = int(kwargs['bat'])
        has_dev = True
    if 'voltage' in kwargs:
        tel.device_metrics.voltage = kwargs['voltage']
        has_dev = True

    if not has_env and not has_dev:
        # defaults for demo
        tel.environment_metrics.temperature = 25.0
        tel.environment_metrics.relative_humidity = 60.0

    mp = sess.make_packet(67, tel.SerializeToString())
    parts = " ".join(f"{k}={v}" for k, v in kwargs.items())
    sess.send_frame(ser, mp, f"TELEMETRY: {parts}")


def cmd_send_nodeinfo(sess: Session, ser: serial.Serial, *,
                      short_name: str = "VNode",
                      long_name: str = "Virtual Node",
                      hw_model: int = 255):
    user = User()
    user.id = f"vnode_{sess.from_node:08X}"
    user.short_name = short_name
    user.long_name = long_name
    user.hw_model = hw_model

    mp = sess.make_packet(4, user.SerializeToString())
    sess.send_frame(ser, mp, f"NODEINFO: '{short_name}' / '{long_name}'")


# -- Режимы --
def listen_mode(ser: serial.Serial, sess: Session, verbose: bool):
    print(f"[*] Listening on {ser.port} @ {ser.baud} baud")
    print(f"[*] Emulating node: {_node_str(sess.from_node)}")
    print(f"[*] Ctrl+C to stop")
    reader = FrameReader()
    try:
        while True:
            if ser.in_waiting > 0:
                data = ser.read(ser.in_waiting)
                frames = reader.feed(data)
                for payload in frames:
                    display_packet(payload, "RX", verbose)
            else:
                time.sleep(0.01)
    except KeyboardInterrupt:
        print("\n[*] Stopped.")


def chat_mode(ser: serial.Serial, sess: Session, verbose: bool):
    import threading

    print(f"[*] Chat mode on {ser.port} @ {ser.baud} baud")
    print(f"[*] Emulating node: {_node_str(sess.from_node)}")
    print(f"[*] Sending to:      {_node_str(sess.to_node)}")
    print(f"[*] Type text to send, or commands:")
    print(f"      /pos LAT LON [ALT]  — send position")
    print(f"      /tel KEY=VALUE ...  — send telemetry (temp/hum/bat/voltage)")
    print(f"      /nodeinfo            — send NodeInfo")
    print(f"      /quit                — exit")
    print()

    reader = FrameReader()
    stop_flag = threading.Event()

    def receiver():
        while not stop_flag.is_set():
            if ser.in_waiting > 0:
                data = ser.read(ser.in_waiting)
                frames = reader.feed(data)
                for payload in frames:
                    display_packet(payload, "RX", verbose)
            else:
                time.sleep(0.01)

    recv = threading.Thread(target=receiver, daemon=True)
    recv.start()

    try:
        while True:
            try:
                line = input()
            except (EOFError, KeyboardInterrupt):
                break
            if not line:
                continue
            line = line.strip()

            if line == "/quit":
                break
            elif line.startswith("/pos "):
                parts = line.split()
                if len(parts) >= 3:
                    try:
                        lat, lon = float(parts[1]), float(parts[2])
                        alt = float(parts[3]) if len(parts) >= 4 else 0.0
                        cmd_send_position(sess, ser, lat, lon, alt)
                    except ValueError:
                        print("[!] /pos LAT LON [ALT]")
                else:
                    print("[!] /pos LAT LON [ALT]")
            elif line.startswith("/tel "):
                kwargs = {}
                for kv in line.split()[1:]:
                    try:
                        k, v = kv.split("=")
                        kwargs[k] = float(v)
                    except Exception:
                        pass
                if kwargs:
                    cmd_send_telemetry(sess, ser, **kwargs)
                else:
                    print("[!] /tel temp=25 hum=60 bat=85 voltage=4.2")
            elif line.startswith("/nodeinfo"):
                cmd_send_nodeinfo(sess, ser)
            elif line.startswith("/"):
                print(f"[!] Unknown: {line}")
                print("    Commands: /quit  /pos  /tel  /nodeinfo")
            else:
                cmd_send_text(sess, ser, line)

    finally:
        stop_flag.set()
        recv.join(timeout=1)
        print("\n[*] Chat ended.")


# -- Автоопределение порта --
def auto_detect_port() -> Optional[str]:
    import serial.tools.list_ports
    ports = list(serial.tools.list_ports.comports())
    if not ports:
        return None
    print("[*] Available ports:")
    for i, p in enumerate(ports):
        print(f"  {i}: {p.device} - {p.description} [{p.hwid}]")
    if len(ports) == 1:
        return ports[0].device
    try:
        choice = input(f"Select port [0-{len(ports)-1}]: ").strip()
        return ports[int(choice)].device
    except (ValueError, IndexError):
        return None


# -- CLI --
def main():
    parser = argparse.ArgumentParser(
        description="Serial Bridge Debug Tool - virtual node emulator for MESH_BRIDGE",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("port", nargs="?", help="COM port (e.g. COM3)")
    parser.add_argument("baud", nargs="?", type=int, default=921600,
                        help="UART baud rate (default 921600)")

    # Modes
    parser.add_argument("--listen", action="store_true", help="Receive-only mode")
    parser.add_argument("--chat", action="store_true", help="Interactive receive + send mode")

    # Send templates
    parser.add_argument("--send-text", metavar="TEXT", help="Send text message")
    parser.add_argument("--send-position", nargs="+", metavar=("LAT", "LON"),
                        help="Send position: --send-position 55.75 37.62 [ALT]")
    parser.add_argument("--send-telemetry", nargs="*", metavar="KEY=VALUE",
                        help="Send telemetry: --send-telemetry temp=25 hum=60 bat=85")
    parser.add_argument("--send-nodeinfo", action="store_true",
                        help="Send NodeInfo of the emulated node")

    # Packet params
    parser.add_argument("--from-node", metavar="HEX",
                        help=f"Sender node ID (default 0x{VIRTUAL_NODE_ID:08X})")
    parser.add_argument("--to-node", metavar="HEX",
                        help="Recipient node ID (default broadcast 0xFFFFFFFF)")
    parser.add_argument("--hop-limit", type=int, default=3,
                        help="Hop limit (default 3)")

    # Other
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose hex dump")
    parser.add_argument("--auto", action="store_true", help="Auto-detect COM port")
    parser.add_argument("--timeout", type=int, default=1, help="Serial timeout in sec (default 1)")

    args = parser.parse_args()

    # Determine if one-shot send
    one_shot = bool(args.send_text or args.send_position or args.send_telemetry or args.send_nodeinfo)

    # Default mode
    if not args.listen and not args.chat and not one_shot:
        args.listen = True

    # Port
    port = args.port
    if not port and args.auto:
        port = auto_detect_port()
        if not port:
            print("[!] No serial ports found.")
            sys.exit(1)
    if not port:
        print("[!] Specify a port, or use --auto")
        sys.exit(1)

    # Parse from/to
    from_node = VIRTUAL_NODE_ID
    if args.from_node:
        from_node = int(args.from_node, 16)

    to_node = NODENUM_BROADCAST
    if args.to_node:
        to_node = int(args.to_node, 16)

    # Parse position
    pos_lat = pos_lon = pos_alt = 0.0
    if args.send_position:
        try:
            pos_lat = float(args.send_position[0]) if len(args.send_position) >= 1 else 0
            pos_lon = float(args.send_position[1]) if len(args.send_position) >= 2 else 0
            pos_alt = float(args.send_position[2]) if len(args.send_position) >= 3 else 0.0
        except ValueError:
            print("[!] Invalid position. Use: --send-position LAT LON [ALT]")
            sys.exit(1)

    # Parse telemetry
    tel_kwargs = {}
    if args.send_telemetry is not None:
        items = args.send_telemetry if isinstance(args.send_telemetry, list) else []
        for kv in items:
            try:
                k, v = kv.split("=")
                tel_kwargs[k] = float(v)
            except Exception:
                print(f"[!] Invalid telemetry arg: {kv}")

    # Session
    sess = Session(from_node, to_node)

    # Connect
    print(f"[*] Opening {port} at {args.baud} baud...")
    ser = serial.Serial(port, args.baud, timeout=args.timeout)
    print(f"[*] Connected. Emulating node {_node_str(from_node)} -> {_node_str(to_node)}")

    try:
        if one_shot:
            if args.send_text:
                cmd_send_text(sess, ser, args.send_text)
            elif args.send_position:
                cmd_send_position(sess, ser, pos_lat, pos_lon, pos_alt)
            elif args.send_telemetry is not None:
                if tel_kwargs:
                    cmd_send_telemetry(sess, ser, **tel_kwargs)
                else:
                    cmd_send_telemetry(sess, ser, temp=25.0, hum=60.0)
            elif args.send_nodeinfo:
                cmd_send_nodeinfo(sess, ser)
        elif args.chat:
            chat_mode(ser, sess, args.verbose)
        else:
            listen_mode(ser, sess, args.verbose)
    finally:
        ser.close()
        print("[*] Serial port closed.")


if __name__ == "__main__":
    main()
