# DONNA AI - Starter Files

## Available Executables

### Windows
- **start_windows.bat** - Starts all background services (Redis, Tor, Worker)
- **stop_windows.bat** - Stops all background services

### Linux
- **start_linux.sh** - Starts all background services (Redis, Tor, Worker)
- **stop_linux.sh** - Stops all background services

### macOS
- **start_mac.sh** - Starts all background services (Redis, Tor, Worker)
- **stop_mac.sh** - Stops all background services

## Usage

### Windows
```cmd
cd "starter files"
start_windows.bat
```

Then manually start Flask:
```cmd
python app.py
```

To stop services:
```cmd
stop_windows.bat
```

### Linux
First, make scripts executable:
```bash
cd "starter files"
chmod +x start_linux.sh stop_linux.sh
```

Start services:
```bash
./start_linux.sh
```

Then manually start Flask:
```bash
python app.py
```

To stop services:
```bash
./stop_linux.sh
```

### macOS
First, make scripts executable:
```bash
cd "starter files"
chmod +x start_mac.sh stop_mac.sh
```

Start services:
```bash
./start_mac.sh
```

Then manually start Flask:
```bash
python app.py
```

To stop services:
```bash
./stop_mac.sh
```

## What Gets Started Automatically

- ✅ Redis Server (if available)
- ✅ Tor Service (if available)
- ✅ RQ Worker (if available)

## What You Need to Start Manually

- ⚠️ Flask Application: `python app.py`

## Notes

- All scripts check if services are already running before starting
- Scripts will gracefully handle missing services
- Logs are saved to `logs/` directory
- Flask must be stopped manually (Ctrl+C in terminal)

