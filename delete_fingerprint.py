import serial, struct, time

PORT = "COM3"      
BAUD = 57600

HEADER = 0xEF01
ADDR   = 0xFFFFFFFF

def send(ser, payload):
    length = len(payload) + 2
    pkt = struct.pack(">HI B H", HEADER, ADDR, 0x01, length) + payload
    pkt += struct.pack(">H", sum(pkt[6:]) & 0xFFFF)
    ser.write(pkt)

def recv(ser):
    buf = b""
    while True:
        b = ser.read(1)
        if not b:
            raise TimeoutError("No response from sensor")
        buf += b
        if len(buf) >= 2 and buf[-2:] == b'\xef\x01':
            break
    rest   = ser.read(7)
    length = struct.unpack(">H", rest[5:7])[0]
    body   = ser.read(length)
    return body[0]  # confirm code

def delete(port, baud, finger_id):
    ser = serial.Serial(port, baud, timeout=2)
    time.sleep(0.2)
    print(f"\n=== Delete Fingerprint  ID: {finger_id} ===\n")

    send(ser, struct.pack(">BHH", 0x0C, finger_id, 1))
    code = recv(ser)

    if code == 0x00:
        print(f"✓ Fingerprint ID {finger_id} deleted successfully")
    elif code == 0x10:
        print(f"✗ Delete failed — ID {finger_id} may not exist")
    else:
        print(f"✗ Error: 0x{code:02X}")

    ser.close()


if __name__ == "__main__":
    fid = int(input("Enter fingerprint ID to delete (0-161): "))
    confirm = input(f"Delete ID {fid}? (yes/no): ").strip().lower()
    if confirm == "yes":
        delete(PORT, BAUD, fid)
    else:
        print("Cancelled.")
