import cec
from time import sleep

print("Initializing...")
cec.init()
tv = cec.Device(cec.CECDEVICE_TV)
print("Initialized!")
print("\nCommands: I = Power On | O = Standby | Q = Quit")

while True:
    cmd = input("\nEnter command: ").strip().lower()

    if cmd == "i":
        print("Powering on TV...")
        tv.power_on()

    elif cmd == "o":
        print("Putting TV on standby...")
        tv.standby()

    elif cmd == "q":
        print("Exiting.")
        break

    else:
        print("Unknown command. Use I, O, or Q.")

    sleep(0.5)
