# DNS Guardian

A professional DNS filtering desktop application with cybersecurity features. DNS Guardian provides real-time DNS filtering, blacklist/whitelist management, RMM software detection, and comprehensive logging through a modern Electron interface.

## Features

- **DNS Filtering**: Block malicious domains and allow only trusted domains
- **Blacklist/Whitelist Management**: Easily manage domain lists through a modern UI
- **RMM Detection**: Automatically detect and block remote management software (AnyDesk, TeamViewer, RustDesk, ScreenConnect)
- **Real-time Logs**: View DNS query logs with detailed information
- **Modern Dashboard**: Cybersecurity-themed interface with statistics and monitoring
- **SQLite Database**: Persistent storage for logs and configuration
- **REST API**: FastAPI backend for seamless communication

## Architecture

```
dns-guardian/
│
├── backend/
│   ├── app.py              # FastAPI REST API
│   ├── dns_server.py       # DNS server with dnslib
│   ├── blacklist.json      # Blacklisted domains
│   ├── whitelist.json      # Whitelisted domains
│   ├── logs.db             # SQLite database (auto-created)
│   └── requirements.txt    # Python dependencies
│
├── electron/
│   ├── main.js             # Electron main process
│   ├── preload.js          # Preload script for security
│   ├── package.json        # Node.js dependencies
│   └── src/
│       ├── index.html      # Main UI
│       ├── style.css       # Cybersecurity theme
│       └── app.js          # Frontend logic
│
└── README.md               # This file
```

## Prerequisites

- **Python 3.8+** for backend
- **Node.js 16+** and **npm** for Electron frontend
- **Windows** (primary target), Linux, or macOS

## Installation

### 1. Clone or Download the Project

```bash
cd dnsProject
```

### 2. Backend Setup

Navigate to the backend directory and install Python dependencies:

```bash
cd backend
pip install -r requirements.txt
```

### 3. Frontend Setup

Navigate to the electron directory and install Node.js dependencies:

```bash
cd ../electron
npm install
```

## Usage

### Starting the Backend

Open a terminal in the `backend` directory:

```bash
cd backend
python app.py
```

The FastAPI server will start on `http://127.0.0.1:8000`

**Note**: To run the DNS server separately (advanced usage):

```bash
python dns_server.py
```

The DNS server will start on port 53 (requires administrator privileges on Windows).

### Starting the Electron Application

Open a new terminal in the `electron` directory:

```bash
cd electron
npm start
```

The DNS Guardian desktop application will launch.

### Development Mode

To run Electron with DevTools open:

```bash
npm run dev
```

## API Endpoints

### Blacklist Management

- `GET /blacklist` - Get all blacklisted domains
- `POST /blacklist/add` - Add domain to blacklist
  - Body: `{"domain": "example.com"}`
- `DELETE /blacklist/remove` - Remove domain from blacklist
  - Body: `{"domain": "example.com"}`

### Whitelist Management

- `GET /whitelist` - Get all whitelisted domains
- `POST /whitelist/add` - Add domain to whitelist
  - Body: `{"domain": "example.com"}`
- `DELETE /whitelist/remove` - Remove domain from whitelist
  - Body: `{"domain": "example.com"}`

### Logs

- `GET /logs` - Get DNS query logs
  - Query params: `?limit=100&offset=0`
- `GET /logs/stats` - Get filtering statistics
- `DELETE /logs/clear` - Clear all logs

### Health Check

- `GET /health` - Check API status

## RMM Detection

DNS Guardian automatically detects and blocks the following RMM software:

- **AnyDesk**: anydesk.com, net.anydesk.com
- **TeamViewer**: teamviewer.com, tv.teamviewer.com, dteamviewer.com
- **RustDesk**: rustdesk.com, rustdesk.net
- **ScreenConnect**: screenconnect.com, connectwise.com, control.com

## Configuration

### Blacklist

Edit `backend/blacklist.json` to add/remove domains:

```json
{
  "domains": [
    "malware-example.com",
    "phishing-site.net"
  ]
}
```

### Whitelist

Edit `backend/whitelist.json` to add/remove domains:

```json
{
  "domains": [
    "google.com",
    "microsoft.com"
  ]
}
```

**Note**: When the whitelist is not empty, only whitelisted domains are allowed. All other domains will be blocked.

## Security Features

- **Input Validation**: All API inputs are validated using Pydantic
- **SQL Injection Protection**: Parameterized queries for SQLite
- **CORS Enabled**: Secure cross-origin resource sharing
- **Context Isolation**: Electron renderer process isolation
- **No Node Integration**: Disabled in renderer for security

## Troubleshooting

### Port 53 Already in Use

If you get an error about port 53 being in use:

1. Stop any other DNS servers running on your system
2. Or change the port in `dns_server.py` (requires updating system DNS settings)

### Backend Not Connecting

Ensure:
1. Python backend is running on `http://127.0.0.1:8000`
2. No firewall is blocking the connection
3. Check the terminal for error messages

### Electron Won't Start

Ensure:
1. Node.js dependencies are installed (`npm install`)
2. Electron is properly installed
3. Check the console for error messages

## Windows-Specific Notes

### Running DNS Server on Port 53

On Windows, binding to port 53 requires administrator privileges:

1. Right-click Command Prompt or PowerShell
2. Select "Run as Administrator"
3. Navigate to the backend directory
4. Run `python dns_server.py`

### Setting DNS to Localhost

To use DNS Guardian as your DNS server:

1. Open Network Settings
2. Change adapter options
3. Right-click your network adapter → Properties
4. Select "Internet Protocol Version 4 (TCP/IPv4)" → Properties
5. Set preferred DNS server to `127.0.0.1`
6. Click OK

## Development

### Project Structure

- **Backend**: Python with FastAPI, dnslib, SQLite
- **Frontend**: Electron with vanilla JavaScript, CSS3
- **Communication**: REST API over localhost
- **Database**: SQLite for logs storage

### Adding New Features

1. **Backend**: Add endpoints in `app.py`
2. **Frontend**: Add UI in `src/index.html` and logic in `src/app.js`
3. **Styling**: Update `src/style.css` following the cybersecurity theme

## License

MIT License - Feel free to use and modify for your needs.

## Support

For issues or questions, please refer to the code comments or create an issue in your project repository.

---

**DNS Guardian** - Professional DNS Filtering for Cybersecurity
