# AMP Server Guide

## Installing Debian
***You don't have to follow these exact instructions, especially if you know what you're doing. However, some steps later on might not work exactly the same if you choose to do something differently.***

- Select Language, Location and Keyboard
- Select the network interface for your wired ethernet connection
- Give your device a hostname, such as `amp-server` — if you don't know what to put in domain, you can leave it blank
- Don't provide a root password, just leave it blank and hit enter
- Enter a username and password. **DON'T FORGET IT**
- For partitions, use the entire disk and put all files in one partition.
- For the package manager, just use the defaults and leave proxy blank
- For software selection, deselect everything except for SSH server and the standard utilities

## Installing AMP:
*Either directly in the command line of your server or via SSH:*

First, install curl by running `sudo apt update && sudo apt install curl -y`

You need to run the install script as root:
```
sudo su -
bash <(curl -fsSL getamp.sh)
``` 

The script will then prompt you to create a username and password—this is used for logging into the AMP dashboard. 
Next, type `y` to choose running docker. For `Enable HTTPS`, type `n` unless you have a domain and want to use port forwarding and HTTPS. (That is not required for this tutorial)

After the script finishes running, you can navigate to the IP address and port that is shown on screen, but **be careful** not to accidentally press ctrl+c as it might exit the script. 

Login with the credential you just created, paste in your license key, and select "Standalone"  

## Installing Playit:
*Either directly in the command line of your server or via SSH:*

Follow the instructions at [playit.gg](https://playit.gg/download/linux). At the time of writing this, the install method is:
``` bash
curl -SsL https://playit-cloud.github.io/ppa/key.gpg | gpg --dearmor | sudo tee /etc/apt/trusted.gpg.d/playit.gpg >/dev/null
echo "deb [signed-by=/etc/apt/trusted.gpg.d/playit.gpg] https://playit-cloud.github.io/ppa/data ./" | sudo tee /etc/apt/sources.list.d/playit-cloud.list
sudo apt update
sudo apt install playit
```

After it's installed, run `playit` and follow the instructions to setup an agent in the playit dashboard. 

### Running Playit as a Service
By default, the script above installs a systemd service file for us. If you're curious, you can view the file's content by running

``` bash
systemctl cat playit
```

and you should get something like

``` ini
# /usr/lib/systemd/system/playit.service
[Unit]
Description=Playit Agent
Documentation=https://playit.gg
Wants=network-pre.target
After=network-pre.target NetworkManager.service systemd-resolved.service

[Service]
ExecStart=/opt/playit/playit --secret_wait --secret_path /etc/playit/playit.toml -l /var/log/playit/playit.log start
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

To start the playit prgram in the background, run

``` bash
sudo systemctl start playit
```

If you like to have the playit program start when your computer boots, you can "enable" the service by running

``` bash
sudo systemctl enable playit
```

To monitor the service these commands can be helpful
``` bash
# Check the status to make sure everything looks okay
sudo systemctl status playit

# Read the logs from the playit program
sudo tail -f /var/log/playit/playit.log
```
