# Hardware Haven Bazzite Console Notes

## Overview
These are notes and snippets for if you would like to build something similar to the living room PC I built in my [video here](https://youtube.com/@hardwarehaven).

***This is not a complete guide, and I can't promise that any of the following will work with your setup. These are just some of the steps that I took and solutions that I found to get my system w0orking the way that I wanted.***

In my video, I installed Bazzite on a PC as a living room "game console". To minimize friction and motivate myself to use it more often, I tried to make the time between deciding to play a game and playing a game as short as possible. To achieve that, I configure the system to wake up when turning on a controller, and then automaticaly turning on the TV via HDMI CEC. To accomplish the latter, I used a USB adapter from Pulse Eight, however many people in the community have had success with other devices, including simple Display Port to HDMI adapters that use a controler that supports CEC tunneling over Display Port. 

Bazzite has a built in ujust toggle that will enable services to send CEC on/standby messages on boot, sleep, and poweroff. I had mixed results with this when using both the Pulse Eight adapter and a DP adapter from UGREEN. I could *usually* run `cec-control onboot` and `cec-control onpoweroff` to get the TV to turn on and go into standby respectively. I could also *usually* get the TV to turn on when the system would wakeup. However, I had issues getting the TV to standby whenever suspending or shutting down. I'm not quite sure why, but with how much variance there is between devices and their CEC implementations, I assume there's a chance that my TV was at least part of the problem.

### My Solution 
The standard bazzite solutions might work for you and for different adapters, but I ended up going a different route. I programmed a simple daemon (tv-cec-daemon) that, using python bindings for libcec, initializes the CEC adapter and waits for input from a client (tv-cec). For some reason when running this setup, the system works perfectly—I think that by having the device already initilaized, I was able to successfully send CEC messages before the system suspended/powered off, or something to that effect.


The scope of this solution is very small.

It can:
- Get the power status of the connected TV
- Send Power On / Standby messages

It cannot:
- Send other CEC messages, such as for setting active or inactive devices, changing the input, etc
- Communicate with devices other than a single TV


*I also want to be very clear that the majority of the code I used **was vibe-coded**. While I have tinkered with coding in the past and feel fairly comfortable working in python, I'm not a programmer. Having an LLM assist with this made the process much quicker. I personally think vibe-coding a project as insignificant as this is a reasonable application of LLMs, but I also like to be as transparent as possible.*

### What I'm Covering:
- System to wake from sleep when controller turns on
- TV to turn on when the system boots or wakes from sleep
- TV to go into standby when system goes to sleep or shuts down. 

### Prerequisites:
- PC with Bazzite Deck installed (this might work with other distros, but no guarantees)
- USB Wireless Controller
    - I used the 8BitDo Ultimate 2C | [Affiliate Link (I receive commision)](https://amzn.to/4tKhmlj)
    - This might work with other similar controllers, I don't know for sure though
- [Pulse Eight USB CEC Adapter](https://www.pulse-eight.com/p/104/usb-hdmi-cec-adapter)
- TV that supports CEC and has CEC enabled
- Shell access (SSH recommended)

## Configuring Wake-From-Controller
### 1. BIOS Settings
It's possible that you will need to adjust settings in the BIOS for wake on USB to work, such as disabling ErP Refer to your motherboard manual or google-fu to make sure that settings are correct.  

### 2. Determine the location of the USB device 
Find the location of your USB dongle
``` bash
#For 8BitDo Controller
sudo dmesg | grep -i 8bitdo 

#For something else, maybe:
sudo dmesg | grep -i controller 
#or just
sudo dmesg | grep -i USB

# This is part of my output for example:
[    4.011260] usb 1-4: Manufacturer: 8BitDo                                                                                                                                                                              [    4.069514] input: 8BitDo 8BitDo Ultimate 2C Wireless Controller Keyboard as /devices/pci0000:00/0000:00:02.1/0000:01:00.0/usb1/1-4/1-4:1.1/0003:2DC8:310A.0008/input/input12
```
The important part here is the `/usb1/1-4/` bit. 

### 3. Enable power/wakeup
See the current wakeup status of USB ports/devices:
``` bash
grep . /sys/bus/usb/devices/*/power/wakeup

#my output - you can see that usb1 is disabled:
/sys/bus/usb/devices/1-7/power/wakeup:disabled
/sys/bus/usb/devices/1-8/power/wakeup:disabled
/sys/bus/usb/devices/3-1/power/wakeup:enabled
/sys/bus/usb/devices/3-2/power/wakeup:enabled
/sys/bus/usb/devices/usb1/power/wakeup:disabled
/sys/bus/usb/devices/usb2/power/wakeup:disabled
/sys/bus/usb/devices/usb3/power/wakeup:disabled
/sys/bus/usb/devices/usb4/power/wakeup:disabled
/sys/bus/usb/devices/usb5/power/wakeup:disabled
/sys/bus/usb/devices/usb6/power/wakeup:disabled

#to enable it:
echo enabled | sudo tee /sys/bus/usb/devices/usb1/power/wakeup
#you may need to change ../usb1/.. to whatever root/port your device is on (ex: /usb3/, /3-1/, etc)

#check again:
grep . /sys/bus/usb/devices/*/power/wakeup

#output
...
/sys/bus/usb/devices/usb1/power/wakeup:enabled
...
```
### 4. Test it.
Try putting the system to sleep, and then powering on the controller. If the system doesn't wake up, you'll need to do a bit of troubleshooting. If the system *does* wake up, we need to...

### 5. Make it permanent
```bash
sudo nano /etc/systemd/system/controller-wake-enable.service
```
Copy the service file from [controller-wake-enable.service](./files/controller-wake-enable.service) and paste it.

If you had to change the root/port, modify the sudo tee command to whatever worked for you. Then hit ctrl-x, then y, then enter to save. 

```bash
#enable the service
sudo systemctl daemon-reload
sudo systemctl enable controller-wake-enable
```
Now even after a reboot, you should be able to run `grep . /sys/bus/usb/devices/*/power/wakeup
` and see that your device has wakeup enabled!

## Configuring HDMI CEC
I would recommend trying the default way of enabling HDMI CEC in bazzite first
```bash
sudo ujust toggle-cec-sleep
#enable
```
If this doesn't work for you, then maybe consider following my setup. Once again, I can't guarantee anything and this solution is probably a bit janky. But it worked for me and might for you. 

### 1. Prep
Make sure all previous CEC services are disabled
```bash
sudo ujust toggle-cec-sleep #set to disabled
sudo systemctl disable cec-onsleep cec-onboot cec-onpoweroff
```
Install dependencies
```bash
sudo rpm-ostree install libcec-devel gcc gcc-c++ make python3-devel
sudo reboot
```
Create python environment and install py-cec
```bash
sudo python3 -m venv /opt/tv-cec-venv
sudo /opt/tv-cec-venv/bin/pip3 install cec
```
Before setting everything up, you can test to see if HDMI CEC is working with a simple test script. This along with all the other files can be found in [files](./files).
```bash
sudo nano ./cec-tests.py
# paste in ./cec-tests.py script 
# ctr-x, y, enter

sudo /opt/tv-cec-venv/bin/python ./cec-tests.py
#Once initialized, I=On | O=Off | Q=Quit
```
### 2. Setup tv-cec
Once again, all the code here can be found in the corresponding files in [files](./files).
```bash
#Create Daemon and client
sudo nano /usr/local/bin/tv-cec-daemon #...paste in code

sudo nano /usr/local/bin/tv-cec #...paste in code

# Make executable:
sudo chmod +x /usr/local/bin/tv-cec-daemon
sudo chmod +x /usr/local/bin/tv-cec

# Create service file:
sudo nano /etc/systemd/system/tv-cec.service #...paste in code

# Enable service
sudo systemctl daemon-reload
sudo systemctl enable tv-cec.service
sudo systemctl start tv-cec.service

sudo systemctl status tv-cec.service #check for errors

# Test
sudo tv-cec status
sudo tv-cec standby
#...
sudo tv-cec on
```
Your TV should hopefully turn on and off when running `sudo tv-cec on` and `sudo tv-cec standby`.

## 3. Create services for boot, sleep, power off
```bash
sudo nano /etc/systemd/system/my-cec-onboot.service #...paste in code
sudo nano /etc/systemd/system/my-cec-onsleep.service #...paste in code
sudo nano /etc/systemd/system/my-cec-onpoweroff.service #...paste in code

# Enable them
sudo systemctl daemon-reload

sudo systemctl enable my-cec-onboot.service my-cec-onsleep.service my-cec-onpoweroff.service
```
Now HOPEFULLY when you put the system to sleep, the TV should turn off, and vice-versa when waking it up. My TV didn't require another request to change input, but that might be an issue for you. If so, you'll have to look into changing tv-cec-daemon.py and tv-cec.py to add other functionality. Unfortunately while tv-cec-daemon is running, you can't use something like cec-client because the device will be locked. 

### Resetting to defaults:
If you want to completely scrap this setup, all you have to do is just disable the service files. Then you can re-enable the default services if they were enabled previously.
```bash
#Disable all the tv-cec stuff
sudo systemctl disable my-cec-onboot.service my-cec-onsleep.service my-cec-onpoweroff.service

sudo systemctl stop tv-cec
sudo systemctl disable tv-cec

#Re-enable old stuff
sudo ujust toggle-cec-sleep #set to enabled
sudo systemctl enable cec-onsleep cec-onboot cec-onpoweroff
```

Then feel free to delete any other files you created following this, or just leave them. 