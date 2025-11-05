# Customer Support Web Interface

A simple web application for managing customer complaints built with Flask and MongoDB.

## Features

- **Submit Complaints**: Easy-to-use form for customers to submit complaints
- **Manage Complaints**: Interface for support agents to view and resolve complaints
- **Analytics Dashboard**: Real-time metrics and performance tracking
- **Responsive Design**: Works on desktop and mobile devices

## Setup Instructions

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Environment Configuration**
   - Copy `.env.example` to `.env`
   - Update the MongoDB connection string if needed
   - Set a secure secret key for production

3. **Test MongoDB Connection** (Optional but recommended)
   ```bash
   python test_connection.py
   ```

4. **Run the Application**
   ```bash
   python app.py
   ```

5. **Access the Application**
   - Open your browser and go to `http://localhost:5000`
   - Submit complaints, manage them, and view analytics

## Troubleshooting

### MongoDB Connection Issues

If you encounter SSL/TLS errors with MongoDB Atlas:

1. **Check Network Connection**: Ensure you have internet access
2. **IP Whitelist**: Add your IP address to MongoDB Atlas Network Access
3. **Cluster Status**: Verify your MongoDB Atlas cluster is running
4. **Connection String**: Ensure the connection string is correct
5. **Firewall**: Check if your firewall is blocking the connection

### Common Error Solutions

- **SSL handshake failed**: The app automatically tries multiple connection methods
- **Timeout errors**: Check your internet connection and MongoDB Atlas status
- **Authentication failed**: Verify your username and password in the connection string

## Project Structure

```
├── app.py                 # Main Flask application
├── complaint_service.py   # Database service layer
├── requirements.txt       # Python dependencies
├── templates/            # HTML templates
│   ├── base.html        # Base template with navigation
│   ├── index.html       # Complaint submission form
│   ├── complaints.html  # Complaint management interface
│   └── analytics.html   # Analytics dashboard
└── static/              # Static assets
    ├── css/style.css    # Custom styles
    └── js/main.js       # JavaScript functionality
```

## Usage

1. **Submit a Complaint**: Go to the home page and fill out the complaint form
2. **Manage Complaints**: Visit the "Manage Complaints" page to view and resolve complaints
3. **View Analytics**: Check the "Analytics" page for performance metrics and insights

## Technologies Used

- **Backend**: Flask (Python)
- **Database**: MongoDB Atlas
- **Frontend**: Bootstrap 5, JavaScript
- **Icons**: Bootstrap Icons