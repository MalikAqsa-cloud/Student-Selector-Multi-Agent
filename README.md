# Intelligent Student Selection & Evaluation Platform

A comprehensive multi-agent application built with **CrewAI**, **FastAPI**, and **Flask** for intelligent student selection through quiz-based ranking and automated video processing.

## ⚡ **READY TO RUN - NO DOCKER REQUIRED!**

This project is **fully functional** and can be run directly on your system without Docker. All dependencies are installed and tested.

### 🚀 **Super Quick Start**
```bash
# 1. Navigate to project directory
cd Student_Selector_Multi_Agent

# 2. Test everything works
python test_platform.py

# 3. Start the platform
python start_platform.py
```

**That's it!** The platform will be running on:
- **Frontend**: http://localhost:3000
- **Backend**: http://localhost:8000  
- **API Docs**: http://localhost:8000/docs

## 🏗️ Architecture Overview

This platform uses a sophisticated multi-tool CrewAI agent that orchestrates the entire student selection and evaluation process:

- **Quiz Generator Tool**: Creates MCQs from topics using AI
- **Quiz Checker Tool**: Evaluates student answers and calculates scores
- **Student Selector Tool**: Ranks students and selects top 10%
- **Email Notifier Tool**: Sends selection notification emails
- **Video Scraper Tool**: Processes uploaded videos and extracts audio
- **Transcript Generator Tool**: Generates transcripts using ASR
- **Interview Email Tool**: Sends final interview invitation emails

## 🔄 Workflow Diagram

```mermaid
graph TD
    A[Student Registration] --> B[Admin Creates Quiz Topic]
    B --> C[AI Generates Quiz Questions]
    C --> D[Students Take Quiz]
    D --> E[Quiz Checker Evaluates Answers]
    E --> F[Student Selector Ranks Students]
    F --> G{Top 10% Selected?}
    G -->|Yes| H[Email Notifier Sends Selection Email]
    G -->|No| I[Student Not Selected]
    
    H --> J[Selected Students Upload Video]
    J --> K[Video Scraper Extracts Audio]
    K --> L[Transcript Generator Creates Transcript]
    L --> M[Interview Email Tool Sends Invitation]
    
    style A fill:#e1f5fe
    style C fill:#f3e5f5
    style E fill:#f3e5f5
    style F fill:#f3e5f5
    style H fill:#f3e5f5
    style K fill:#f3e5f5
    style L fill:#f3e5f5
    style M fill:#f3e5f5
    style I fill:#ffebee
```

## 🚀 Features

### Student Features
- **Registration**: Simple form submission with student ID generation
- **Quiz Taking**: Interactive quiz interface with progress tracking
- **Status Dashboard**: Real-time status updates and progress timeline
- **Video Upload**: MP4 file upload for selected students
- **Transcript Viewing**: Access to generated transcripts and summaries
- **Email Notifications**: Automated email updates throughout the process

### Admin Features
- **Topic Management**: Create and manage quiz topics
- **Quiz Generation**: AI-powered quiz question generation
- **Student Monitoring**: View all students, scores, and progress
- **Selection Control**: Run automated student selection process
- **Leaderboard**: Real-time ranking of students by performance
- **Email Management**: Track email notification status
- **Excel Export**: Download CSV files for manual Excel management and analysis

### Multi-Tool Agent Capabilities
- **Intelligent Quiz Generation**: Creates contextually relevant questions
- **Automated Evaluation**: Fair and consistent answer checking
- **Smart Selection**: Ranks students and selects top performers
- **Email Automation**: Personalized email notifications
- **Video Processing**: Automated audio extraction and transcript generation
- **Workflow Orchestration**: Seamless coordination of all processes

## 🛠️ Technology Stack

### Backend
- **FastAPI**: Modern Python web framework with automatic API documentation
- **CrewAI**: Multi-agent orchestration with specialized tools
- **SQLAlchemy**: Database ORM with SQLite/PostgreSQL support
- **Background Tasks**: Asynchronous processing for heavy operations
- **Email Services**: SMTP and SendGrid integration

### Frontend
- **Flask**: Lightweight Python web framework
- **Jinja2**: Template engine for dynamic HTML generation
- **TailwindCSS**: Utility-first CSS framework
- **Font Awesome**: Icon library for enhanced UI
- **Responsive Design**: Mobile-friendly interface

### AI/ML
- **CrewAI Multi-Tool Agent**: Centralized agent with multiple specialized tools
- **OpenAI GPT-3.5**: Quiz generation and evaluation
- **Google Gemini**: Alternative LLM for quiz generation
- **AssemblyAI**: Professional speech-to-text service
- **Whisper**: Local ASR fallback for transcript generation

## 📋 Prerequisites

- Python 3.11+
- Docker & Docker Compose (optional)
- API Keys:
  - OpenAI API key
  - Google API key (for Gemini)
  - AssemblyAI API key (optional)
  - Email service credentials (SMTP/SendGrid)

## 🔧 Installation & Setup

### Quick Start (Recommended)

```bash
# 1. Clone and navigate to the project
git clone <repository-url>
cd Student_Selector_Multi_Agent

# 2. Run the automated setup script
chmod +x run.sh
./run.sh

# 3. Follow the interactive prompts
```

### Manual Setup

#### 1. Clone the Repository

```bash
git clone <repository-url>
cd Student_Selector_Multi_Agent
```

#### 2. Environment Configuration

```bash
# Copy environment template
cp env.example .env

# Edit .env with your API keys
nano .env
```

Required environment variables:
```env
# Database
DATABASE_URL=sqlite:///./student_selection_platform.db

# AI APIs (at least one required)
OPENAI_API_KEY=your_openai_api_key_here
GOOGLE_API_KEY=your_google_api_key_here
ASSEMBLYAI_API_KEY=your_assemblyai_api_key_here

# Email Configuration (optional for development)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
FROM_EMAIL=noreply@yourdomain.com

# Application
SECRET_KEY=your_secret_key_here
FRONTEND_URL=http://localhost:3000
BACKEND_URL=http://localhost:8000
```

#### 3. Install Dependencies

```bash
# Install backend dependencies
pip install -r requirements.txt

# Install frontend dependencies
pip install -r frontend/requirements.txt
```

#### 4. Test the Setup

```bash
# Run the test suite
python test.py
```

#### 5. Start the Services

**Option A: Using the startup script**
```bash
python start.py
```

**Option B: Manual startup**

Terminal 1 (Backend):
```bash
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Terminal 2 (Frontend):
```bash
cd frontend
python app.py
```

#### 6. Docker Setup (Alternative)

```bash
# Build and start all services
docker-compose up --build

# Or run individual services
docker-compose up backend
docker-compose up frontend
```

### Access the Platform

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 📊 Manual Excel Management

The platform provides CSV export functionality for manual Excel management instead of automated Google Sheets integration:

### Export Features
- **Students Export**: Complete student data including registration, quiz scores, selection status, video submission, and email notifications
- **Leaderboard Export**: Ranked list of students with scores and selection status
- **CSV Format**: Compatible with Excel, Google Sheets, and other spreadsheet applications

### How to Use
1. **Access Admin Dashboard**: Navigate to the admin panel
2. **Export Data**: Click "Export Students CSV" or "Export Leaderboard CSV" buttons
3. **Download Files**: CSV files are automatically downloaded with timestamps
4. **Import to Excel**: Open the CSV files in Excel for further analysis
5. **Manual Management**: Use Excel for additional reporting, analysis, and data manipulation

### Export Data Fields
- Student ID, Name, Email, Phone
- Registration Date
- Quiz Completion Status and Score
- Selection Status and Rank
- Video Submission Details
- Transcript Generation Status
- Email Notification Status

## 📊 Multi-Tool Agent Architecture

### Agent Tools Overview

1. **Quiz Generator Tool**
   - Input: Topic name and description
   - Output: 10 multiple-choice questions with correct answers
   - Uses: OpenAI GPT-3.5 or Google Gemini

2. **Quiz Checker Tool**
   - Input: Questions and student answers
   - Output: Detailed evaluation with score and feedback
   - Features: Automatic grading and explanation generation

3. **Student Selector Tool**
   - Input: Student scores and selection criteria
   - Output: Ranked students with top 10% selection
   - Features: Configurable selection percentage

4. **Email Notifier Tool**
   - Input: Student email and notification type
   - Output: Personalized email delivery confirmation
   - Features: HTML templates and delivery tracking

5. **Video Scraper Tool**
   - Input: Video file path
   - Output: Extracted audio file
   - Features: Multiple format support and validation

6. **Transcript Generator Tool**
   - Input: Audio file path
   - Output: Generated transcript text
   - Features: AssemblyAI and Whisper fallback

7. **Interview Email Tool**
   - Input: Student details and interview information
   - Output: Interview invitation email
   - Features: Automated scheduling and reminders

## 🎯 Usage Guide

### For Students

1. **Register**: Visit the homepage and fill out the registration form
2. **Take Quiz**: Access available quiz topics and complete the assessment
3. **Check Status**: Monitor your progress and selection status
4. **Upload Video**: If selected, upload your MP4 video presentation
5. **View Transcript**: Access the generated transcript after processing
6. **Attend Interview**: Receive and respond to interview invitations

### For Admins

1. **Create Topics**: Add new quiz topics with descriptions
2. **Generate Quizzes**: Use AI to create questions for topics
3. **Monitor Students**: Track registration, quiz completion, and scores
4. **Run Selection**: Execute the automated selection process
5. **Manage Process**: Oversee video uploads and transcript generation
6. **Track Emails**: Monitor email delivery and student responses
7. **Export Data**: Download CSV files for manual Excel management and analysis

## 🔍 API Endpoints

### Student Management
- `POST /api/v1/register-student` - Register new student
- `GET /api/v1/student/{id}/status` - Get student status
- `GET /api/v1/student/{id}/quiz/{topic_id}` - Get quiz questions
- `POST /api/v1/student/{id}/submit-quiz` - Submit quiz answers
- `POST /api/v1/student/{id}/upload-video` - Upload video file
- `GET /api/v1/student/{id}/transcript` - Get transcript

### Admin Management
- `GET /api/v1/students` - Get all students
- `GET /api/v1/leaderboard` - Get student leaderboard
- `POST /api/v1/create-quiz-topic` - Create quiz topic
- `POST /api/v1/generate-quiz/{topic_id}` - Generate quiz questions
- `GET /api/v1/quiz/{topic_id}/questions` - View quiz questions
- `POST /api/v1/run-selection` - Run student selection process
- `GET /api/v1/export-students-csv` - Export all students data to CSV
- `GET /api/v1/export-leaderboard-csv` - Export leaderboard data to CSV

## 🧪 Testing

### Backend Testing
```bash
cd backend
python -m pytest tests/
```

### Frontend Testing
```bash
cd frontend
python -m pytest tests/
```

### Manual Testing Workflow
1. Register test students
2. Create quiz topics
3. Generate quiz questions
4. Students take quizzes
5. Run selection process
6. Selected students upload videos
7. Verify transcript generation
8. Check email notifications

## 🚀 Deployment

### Production Deployment

1. **Environment Setup**
```bash
# Production environment variables
export DATABASE_URL=postgresql://user:pass@host:port/db
export OPENAI_API_KEY=your_production_key
export SECRET_KEY=your_production_secret
export SMTP_HOST=your_smtp_host
export SMTP_USERNAME=your_email
export SMTP_PASSWORD=your_password
```

2. **Backend Deployment**
```bash
# Using Gunicorn for production
gunicorn backend.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

3. **Frontend Deployment**
```bash
# Using Gunicorn for Flask
gunicorn -w 4 -b 0.0.0.0:3000 app:app
```

### Docker Production
```bash
# Build production images
docker-compose -f docker-compose.prod.yml up --build
```

## 🔧 Configuration

### Agent Configuration

The multi-tool agent can be configured in `agents/multitool_agent.py`:

```python
# Example: Modify agent behavior
agent = IntelligentStudentSelectionAgent()
agent.llm = ChatOpenAI(model="gpt-4", temperature=0.3)  # Use GPT-4
```

### Email Configuration

Configure email templates in `backend/services/email_service.py`:

```python
# Customize email templates
template = Template("""
    <html>
    <body>
        <h1>Custom Email Template</h1>
        <p>Hello {{ student_name }}!</p>
        <!-- Your custom content -->
    </body>
    </html>
""")
```

### Database Configuration

Switch between SQLite and PostgreSQL:

```python
# SQLite (development)
DATABASE_URL = "sqlite:///./student_selection_platform.db"

# PostgreSQL (production)
DATABASE_URL = "postgresql://user:pass@localhost:5432/student_selection_platform"
```

## 📈 Monitoring & Logging

### Logging Configuration
```python
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
```

### Health Checks
- Backend: `GET /health`
- Frontend: Built-in Flask health monitoring

### Performance Monitoring
- Agent execution times
- Email delivery rates
- Video processing success rates
- Database query performance

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Troubleshooting

### Common Issues

1. **Agent Tool Errors**
   - Verify all API keys are correctly set
   - Check tool input validation
   - Review agent logs for specific errors

2. **Email Delivery Issues**
   - Verify SMTP credentials
   - Check email service quotas
   - Review email templates for errors

3. **Video Processing Failures**
   - Ensure ffmpeg is installed
   - Check file format compatibility
   - Verify audio extraction permissions

4. **Database Connection Issues**
   - Check database URL configuration
   - Verify database permissions
   - Run migrations if needed

### Support

For issues and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review the API documentation
- Check agent execution logs

## 🔮 Future Enhancements

- [ ] Real-time WebSocket notifications
- [ ] Advanced analytics dashboard
- [ ] Multi-language support
- [ ] Mobile app development
- [ ] Integration with LMS platforms
- [ ] Advanced AI model fine-tuning
- [ ] Batch processing capabilities
- [ ] Advanced reporting features
- [ ] Video streaming support
- [ ] Automated interview scheduling

---

**Built with ❤️ using CrewAI Multi-Tool Agents, FastAPI, and Flask**