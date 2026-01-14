# 🚀 Daniel's Command Runner

## What Is This?

A **simple, beginner-friendly program** that automatically enters commands into any console, terminal, or text interface for you. Instead of manually typing hundreds of commands, this tool does it automatically.

**Perfect for:**
- Network engineers running router/switch commands
- System administrators executing repetitive scripts
- Anyone who needs to enter lots of commands into a console

---

## ⚡ Quick Start (5 Minutes)

### Step 1: Install Python (One Time Only)

**On Windows:**
1. Go to [python.org/downloads](https://www.python.org/downloads/)
2. Click the big yellow "Download Python" button
3. Run the downloaded file
4. **⚠️ IMPORTANT: Check the box that says "Add Python to PATH"**
5. Click "Install Now"
6. Wait for it to finish

**On Mac:**
1. Open Terminal (press Cmd+Space, type "Terminal", press Enter)
2. Copy and paste this command:
   ```
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```
3. Press Enter and follow the prompts
4. Then run:
   ```
   brew install python
   ```

### Step 2: Download This Program

1. Download the `daniels_command_runner.py` file
2. Put it somewhere easy to find (like your Desktop)

### Step 3: Run the Program

**On Windows:**
- Double-click `Start_Windows.bat`
- OR open Command Prompt, navigate to the folder, and type:
  ```
  python daniels_command_runner.py
  ```

**On Mac:**
- Double-click `start_mac.command`
- OR open Terminal, navigate to the folder, and type:
  ```
  python3 daniels_command_runner.py
  ```

---

## 📖 How to Use (Step by Step)

### When You Open the Program

You'll see a **Welcome Screen**. Click "Let's Get Started" to begin.

### Step 1: Open Your Target Console

Open the software/console where you want to enter commands. This could be:
- A network switch CLI
- A terminal/command prompt
- Any application with a text input box

**Position both windows so you can see them at the same time.**

Click "I've Opened My Console" when ready.

### Step 2: Tell the Program Where to Type Commands

1. Click the **"🎯 Start Capture"** button
2. Move your mouse cursor to the **command input box** in your target software
3. Press **ENTER** on your keyboard to save that location
4. You'll see the X and Y coordinates appear

**⚠️ Important:** Don't move or resize your target window after this step!

### Step 3: Tell the Program Where the Send Button Is

1. Click **"🎯 Start Capture"** again
2. Move your mouse to the **Send/Enter/Execute button** in your target software
3. Press **ENTER** to save

If your software uses Enter key to send (no button), capture the location of the text box itself.

### Step 4: Upload Your Commands

1. Click **"📁 Browse CSV"**
2. Select your CSV file containing commands
3. The program will show you a preview of the commands

**Your CSV file should look like this:**
```
Commands
show version
show interfaces
configure terminal
hostname MyRouter
exit
write memory
```

- **One column only**
- **First row is the header** (automatically skipped)
- **Each row after is one command**

### Step 5: Set the Timing

Choose how long to wait between commands:
- Use the **quick preset buttons** (1s, 3s, 5s, 10s, 30s)
- Or type a custom time

**Tip:** Start with longer wait times (5-10 seconds) and reduce if everything works.

### Step 6: Test First!

1. Click **"🧪 Test First Command"**
2. You have 3 seconds to click on your target window
3. Watch the first command get entered
4. If it worked, click "Yes" to run all remaining commands

### Step 7: Run All Commands

If you skipped the test:
1. Click **"▶ Run All Commands"**
2. Switch to your target window within 3 seconds
3. Watch the magic happen!

**During execution you can:**
- Click **⏸ Pause** to pause (click again to resume)
- Click **⏹ Stop** to stop completely
- **Move mouse to any screen corner** for emergency stop

---

## 🛡️ Safety Features

| Feature | How It Works |
|---------|--------------|
| **Emergency Stop** | Move your mouse to ANY corner of the screen |
| **Pause/Resume** | Click Pause anytime, resume when ready |
| **Test Mode** | Always test with one command first |
| **3-Second Delay** | Time to switch windows before commands start |
| **Progress Tracking** | See exactly which command is running |

---

## 📝 Creating Your CSV File

### Using Excel or Google Sheets

1. Open Excel or Google Sheets
2. Type your commands in **Column A only**
3. Put a header in row 1 (like "Commands")
4. Save as CSV:
   - Excel: File → Save As → Choose "CSV" format
   - Google Sheets: File → Download → Comma-separated values (.csv)

### Using Notepad

1. Open Notepad
2. Type your commands like this:
   ```
   Commands
   first command here
   second command here
   third command here
   ```
3. Save as: `mycommands.csv` (make sure to select "All Files" as file type)

### Example CSV Content

```
Commands
enable
configure terminal
interface GigabitEthernet0/1
description Uplink to Core
ip address 192.168.1.1 255.255.255.0
no shutdown
exit
interface GigabitEthernet0/2
description Server Connection
ip address 192.168.2.1 255.255.255.0
no shutdown
exit
end
write memory
```

---

## ⚙️ Advanced: External Trigger

For precise timing (when you need to wait for a command to actually finish):

1. Check **"Use external trigger instead of fixed wait time"**
2. Set the trigger file path (default works fine)
3. When your command finishes, have your system create that file
4. The program will wait for the file before sending the next command

**Example trigger script (run on your target system):**
```bash
# After command completes:
touch /tmp/command_done.txt
```

---

## ❓ Troubleshooting

### "Python is not recognized"
- **Windows:** Reinstall Python and make sure to check "Add Python to PATH"
- **Mac:** Use `python3` instead of `python`

### Commands Not Typing Correctly
- Make sure the command box is clicked/focused
- Increase the wait time
- Check that your target window hasn't moved

### Coordinates Are Wrong
- Recapture the coordinates
- Make sure you haven't moved or resized the target window
- Try manually editing the X/Y values if you know the exact position

### Program Clicks Wrong Spot
- Your target window moved - recapture coordinates
- Screen resolution changed - recapture coordinates
- Using multiple monitors - make sure both windows are on the same screen

### Emergency Stop Not Working
- The program checks for mouse-in-corner every few milliseconds
- Move mouse firmly into a corner and hold it there

---

## 📁 Files Included

| File | Purpose |
|------|---------|
| `daniels_command_runner.py` | The main program |
| `Start_Windows.bat` | Easy launcher for Windows |
| `start_mac.command` | Easy launcher for Mac |
| `sample_commands.csv` | Example CSV file |
| `README.md` | This guide |

---

## 💡 Tips for Best Results

1. **Test First** - Always use the test button before running all commands
2. **Longer Wait Times** - Start with 5+ seconds, reduce if stable
3. **Don't Touch** - Don't move your mouse or type during execution
4. **Same Screen** - Keep both windows on the same monitor
5. **Save Settings** - Your coordinates are saved automatically

---

## 🔧 Technical Details

- **Language:** Python 3.9+
- **Dependencies:** pyautogui (auto-installed)
- **Platforms:** Windows 10/11, macOS 10.14+
- **Settings saved to:** `~/.daniels_command_runner.json`

---

## Need Help?

If something isn't working:
1. Check the Troubleshooting section above
2. Make sure Python is installed correctly
3. Try running from command line to see error messages
4. Restart the program and recapture coordinates

---

Made with ❤️ for Daniel
