# Call of Dragons Farmer

A Python automation tool for managing Call of Dragons game instances in LDPlayer Android emulators.

## Features

- **Multi-Emulator Support**: Control multiple LDPlayer instances simultaneously
- **Task-Based Automation**: Select different tasks for each emulator
- **Image Recognition**: Verify game states using computer vision
- **User-Friendly GUI**: Easy-to-use interface with checkboxes and controls
- **Logging**: Comprehensive logging for debugging and monitoring

## Prerequisites

### Software Requirements

1. **LDPlayer** - Android emulator
   - Download from: https://www.ldplayer.net/
   - Install and set up at least one emulator instance

2. **Android Debug Bridge (ADB)**
   - Usually included with LDPlayer
   - Or download Android SDK Platform Tools

3. **Python 3.8+**
   - Download from: https://www.python.org/

### Game Setup

1. Install "Call of Dragons" in your LDPlayer emulator(s)
2. Complete initial game setup and tutorials
3. Ensure the game runs smoothly in your emulator

## Installation

1. Clone or download this repository
2. Open terminal/command prompt in the project folder
3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

### 1. LDPlayer Setup

- Make sure LDPlayer is installed and working
- Create emulator instances as needed
- Enable ADB debugging in emulator settings (if required)

### 2. Reference Images Setup

The automation system uses image recognition to identify game UI elements. You need to create reference images:

1. Run the application once to generate debug screenshots
2. Navigate to `resources/images/debug/` folder
3. Use an image editor to crop the following reference images:

Required reference images:
- `game_launched.png` - Unique element visible when game is fully loaded
- `main_city.png` - Main city screen identifier  
- `collect_button.png` - Resource collection button
- `alliance_button.png` - Alliance menu button
- `events_button.png` - Events menu button

Place these cropped images in the `resources/images/` folder.

### 3. Configuration File

Edit `config/settings.json` to customize:
- LDPlayer installation path (if not auto-detected)
- Game package name
- Automation timing settings
- Image matching thresholds

## Usage

### Starting the Application

Run the main application:
```bash
python main.py
```

### Using the GUI

1. **Refresh Emulators**: Click to scan for available LDPlayer instances
2. **Select Emulators**: Choose which emulator instances to control
3. **Select Tasks**: Check the tasks you want to run:
   - Task 1: Basic Farming - Collect resources and manage basic activities
   - Task 2: Event Participation - Participate in daily events  
   - Task 3: Alliance Activities - Help alliance members and donate
   - Task 4: Research Queue - Manage research progression
   - Task 5: Building Upgrades - Monitor and upgrade buildings
4. **Start Automation**: Click "Start Automation" to begin

### Automation Process

For each selected emulator, the application will:
1. Start the emulator instance
2. Wait for emulator to fully load
3. Launch Call of Dragons game
4. Wait 60 seconds for game to load
5. Verify game launched successfully
6. Execute selected tasks in sequence

## Tasks Description

### Task 1: Basic Farming
- Collects resources from farms, lumber mills, quarries, and mines
- Claims free chests and daily rewards
- Collects alliance gifts

### Task 2: Event Participation  
- Participates in daily events
- Claims daily login rewards
- Checks for special events

### Task 3: Alliance Activities
- Helps alliance members with requests
- Donates to alliance technology
- Participates in alliance events

### Task 4: Research Queue
- Checks for completed research
- Starts new research projects
- Manages research priorities

### Task 5: Building Upgrades
- Monitors building construction
- Starts new building upgrades
- Manages construction queue

## Troubleshooting

### Common Issues

**"Emulator not found"**
- Ensure LDPlayer is installed and running
- Check if LDPlayer path is correct in settings
- Try refreshing the emulator list

**"Game verification failed"**
- Ensure reference images are properly created
- Check if Call of Dragons is installed and working
- Verify game is fully loaded before automation starts

**"ADB connection failed"**
- Make sure ADB is installed and in PATH
- Enable developer options in Android emulator
- Try connecting ADB manually first

### Debug Mode

Enable detailed logging by setting log level to "DEBUG" in config/settings.json.
Check log files in the `logs/` folder for detailed execution information.

## File Structure

```
CallOfDragons_Farmer/
├── main.py                 # Main application entry point
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── src/
│   ├── gui/
│   │   └── main_window.py # GUI interface
│   ├── automation/
│   │   ├── task_manager.py    # Task execution logic
│   │   └── image_validator.py # Image recognition
│   └── emulator/
│       └── ldplayer_controller.py # LDPlayer control
├── config/
│   ├── default_settings.json # Default configuration
│   └── settings.json         # User configuration
├── resources/
│   └── images/              # Reference images
└── logs/                   # Application logs
```

## Safety and Best Practices

- **Start Small**: Test with one emulator and basic tasks first
- **Monitor Initially**: Watch the automation to ensure it works correctly
- **Regular Breaks**: Don't run automation 24/7 to avoid detection
- **Manual Checks**: Periodically check your game accounts manually
- **Backup**: Keep backups of your game progress

## Legal Notice

This tool is for educational and personal use only. Make sure to comply with the game's Terms of Service and any applicable laws. The developers are not responsible for any consequences of using this automation tool.

## Support

If you encounter issues:
1. Check the troubleshooting section above
2. Review log files for error details
3. Ensure all prerequisites are properly installed
4. Test with a single emulator and basic task first

## Contributing

Feel free to submit improvements, bug fixes, or additional features through pull requests.
