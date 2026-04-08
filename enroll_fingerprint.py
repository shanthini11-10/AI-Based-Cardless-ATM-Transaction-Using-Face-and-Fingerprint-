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

def wait_finger(ser, label):
    print(label)
    while True:
        send(ser, bytes([0x01]))          # GenImg
        code = recv(ser)
        if code == 0x00:
            return True
        if code != 0x02:                  # 0x02 = no finger
            print(f"  Error: 0x{code:02X}")
            return False
        time.sleep(0.1)

def enroll(port, baud, finger_id):
    ser = serial.Serial(port, baud, timeout=2)
    time.sleep(0.2)
    print(f"\n=== Enroll Fingerprint  ID: {finger_id} ===\n")

    if not wait_finger(ser, "Place finger on sensor (scan 1/2)..."):
        ser.close(); return

    send(ser, bytes([0x02, 0x01]))       
    if recv(ser) != 0x00:
        print("Feature extraction failed (scan 1)"); ser.close(); return
    print("  Scan 1 OK")

    print("Lift finger...")
    time.sleep(1.5)
    while True:
        send(ser, bytes([0x01]))
        if recv(ser) == 0x02:            
            break
        time.sleep(0.1)

    if not wait_finger(ser, "Place SAME finger again (scan 2/2)..."):
        ser.close(); return

    send(ser, bytes([0x02, 0x02]))       
    if recv(ser) != 0x00:
        print("Feature extraction failed (scan 2)"); ser.close(); return
    print("  Scan 2 OK")

    send(ser, bytes([0x05]))              
    if recv(ser) != 0x00:
        print("Templates did not match"); ser.close(); return

    send(ser, struct.pack(">BBH", 0x06, 0x01, finger_id))
    if recv(ser) == 0x00:
        print(f"\n✓ Fingerprint enrolled successfully as ID {finger_id}")
    else:
        print("Failed to store fingerprint")

    ser.close()


if __name__ == "__main__":
    fid = int(input("Enter fingerprint ID to enroll (0-161): "))
    enroll(PORT, BAUD, fid)
