## How the Program Works
**ServerThread Class**: Handles the server operations in a separate thread to prevent blocking the GUI. It listens on port 32000 and handles incoming commands.

**handle_command:** Handles DIR, LOAD, and SAVE commands.

**handle_save:** Handles data frames up to 65535 bytes.

**ServerApp Class:** The PyQt GUI which contains a TextEdit to display received commands and their summaries, and a Quit button to exit the application.

### Commands
**DIR:** Lists all files in the current directory and sends this list back to the client.

**LOAD:** Reads the specified file from the local directory and sends its contents to the client. If the file does not exist, it sends "File not found".

**SAVE:** Receives data from the client and saves it to the specified filename. It reads the first 19 bytes as the header, extracts the length of the data from bytes 13 and 14, and then receives and writes the subsequent data to the new file.

### Running PicoServer
First, install PyQt5:
```
pip install PyQt5
```

Then: 
```
python PicoServer.py
```
