# 🔍 Enerzium Compliance Checker

A Streamlit-based compliance checking tool powered by OpenAI Assistant API. This tool enables dual-mode operation:
- **KB Query Mode**: Ask questions using the Knowledge Base
- **Submission Check Mode**: Perform clause-level compliance audits on uploaded documents

## ✨ Features

- 📚 View Knowledge Base documents upfront
- 📄 Support for PDF, TXT, DOC, and DOCX files
- 🔍 Clause-level compliance checking
- 📊 Detailed audit reports with confidence scores
- 💾 Automatic metadata logging for submissions
- ⬇️ Download compliance reports
- 🎨 Clean, centered UI with modern styling

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- OpenAI API account with Assistant API access
- OpenAI Assistant with Knowledge Base files uploaded

### Setup Steps

1. **Clone the repository**
```bash
   git clone https://github.com/yourusername/enerzium-compliance-checker.git
   cd enerzium-compliance-checker
```

2. **Create a virtual environment** (recommended)
```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
```

3. **Install dependencies**
```bash
   pip install -r requirements.txt
```

4. **Configure environment variables**
   - Copy `.env.example` to `.env`
   - Add your OpenAI API key and Assistant ID:
```bash
   OPENAI_API_KEY=sk-your-actual-key-here
   ASSISTANT_ID=asst_your-assistant-id-here
```

## 🎯 Usage

1. **Start the application**
```bash
   streamlit run enerzium_compliance_checker.py
```

2. **Access the app**
   - Open your browser to `http://localhost:8501`

3. **Two modes of operation**:
   
   **KB Query Mode** (No file upload):
   - Enter your question about compliance requirements
   - Click "Run Analysis"
   - Get answers from the Knowledge Base
   
   **Submission Check Mode** (Upload a file):
   - Upload a PDF, TXT, DOC, or DOCX document
   - Enter audit instructions (optional)
   - Click "Run Analysis"
   - Receive detailed compliance audit report

## 📋 Setting Up Your OpenAI Assistant

1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Navigate to Assistants
3. Create a new Assistant or use existing one
4. Upload your compliance documents to the Assistant's Knowledge Base
5. Enable "File Search" tool
6. Copy the Assistant ID (starts with `asst_`)

## 📁 Project Structure
```
enerzium-compliance-checker/
├── enerzium_compliance_checker.py  # Main application
├── requirements.txt                 # Python dependencies
├── .env.example                     # Environment template
├── .gitignore                       # Git ignore rules
├── README.md                        # This file
└── runs_log/                        # Auto-generated run metadata (gitignored)
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | Your OpenAI API key | Yes |
| `ASSISTANT_ID` | OpenAI Assistant ID | Yes |

### Supported File Types

- **PDF** (.pdf) - Portable Document Format
- **TXT** (.txt) - Plain text files
- **DOC/DOCX** (.doc, .docx) - Microsoft Word documents

## 📊 Features Breakdown

### Knowledge Base Display
- View all uploaded KB documents when app loads
- See file names, sizes, and IDs
- Verify vector store configuration

### Compliance Audit Output
- Executive Summary
- Clause-level compliance table
- Severity ratings (Critical/Major/Minor)
- Evidence references
- Confidence scores
- Downloadable reports

### Metadata Logging
- Automatic logging of submission checks
- Stored in `runs_log/` directory
- Includes thread ID, run ID, file checksum, and timestamp

## 🛠️ Troubleshooting

**Issue**: "No Knowledge Base files found"
- **Solution**: Ensure files are uploaded to your Assistant's vector store, not just as files

**Issue**: "Error reading PDF/DOC"
- **Solution**: Check file isn't corrupted or password-protected

**Issue**: "API key not found"
- **Solution**: Verify `.env` file exists and contains valid credentials

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Authors

- Your Name - [Your GitHub](https://github.com/yourusername)

## 🙏 Acknowledgments

- OpenAI for the Assistant API
- Streamlit for the web framework
- All contributors and users

## 📞 Support

For issues and questions, please open an issue on GitHub.

---
**Note**: This tool requires an active OpenAI API subscription and Assistant API access.