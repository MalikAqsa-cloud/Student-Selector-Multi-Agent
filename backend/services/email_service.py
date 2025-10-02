"""
Email Service for sending notifications to students
"""

import os
import logging
from typing import Optional
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import sendgrid
from sendgrid.helpers.mail import Mail, Email, To, Content
from jinja2 import Template

logger = logging.getLogger(__name__)

class EmailService:
    """Service for sending emails to students"""
    
    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_username = os.getenv("SMTP_USERNAME")
        self.smtp_password = os.getenv("SMTP_PASSWORD")
        self.from_email = os.getenv("FROM_EMAIL", "noreply@studentplatform.com")
        self.sendgrid_api_key = os.getenv("SENDGRID_API_KEY")
        
        # Initialize SendGrid if API key is provided
        if self.sendgrid_api_key:
            self.sg = sendgrid.SendGridAPIClient(api_key=self.sendgrid_api_key)
        else:
            self.sg = None
    
    def send_selection_email(self, student_email: str, student_name: str) -> bool:
        """Send selection notification email to student"""
        try:
            subject = "🎉 Congratulations! You've been selected for the next round"
            
            # Email template
            template = Template("""
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #2c5aa0;">Congratulations {{ student_name }}!</h2>
                    
                    <p>We're excited to inform you that you have been selected to proceed to the next round of our evaluation process!</p>
                    
                    <div style="background-color: #f0f8ff; padding: 15px; border-radius: 5px; margin: 20px 0;">
                        <h3 style="color: #2c5aa0; margin-top: 0;">Next Steps:</h3>
                        <ol>
                            <li>Visit the student portal: <a href="{{ frontend_url }}/dashboard/{{ student_id }}">{{ frontend_url }}/dashboard/{{ student_id }}</a></li>
                            <li>Upload your video submission (MP4 format)</li>
                            <li>Wait for transcript generation</li>
                            <li>You'll receive interview details via email</li>
                        </ol>
                    </div>
                    
                    <p><strong>Important:</strong> Please submit your video within 7 days of receiving this email.</p>
                    
                    <p>If you have any questions, please don't hesitate to contact us.</p>
                    
                    <p>Best regards,<br>
                    The Selection Committee</p>
                    
                    <hr style="margin: 30px 0; border: none; border-top: 1px solid #eee;">
                    <p style="font-size: 12px; color: #666;">
                        This is an automated message. Please do not reply to this email.
                    </p>
                </div>
            </body>
            </html>
            """)
            
            # Render template
            html_content = template.render(
                student_name=student_name,
                frontend_url=os.getenv("FRONTEND_URL", "http://localhost:3000"),
                student_id="your_id"  # This would be passed from the calling function
            )
            
            # Send email
            success = self._send_email(student_email, subject, html_content)
            
            if success:
                logger.info(f"Selection email sent successfully to {student_email}")
            else:
                logger.error(f"Failed to send selection email to {student_email}")
            
            return success
            
        except Exception as e:
            logger.error(f"Error sending selection email: {str(e)}")
            return False
    
    def send_interview_email(self, student_email: str, student_name: str) -> bool:
        """Send interview invitation email to student"""
        try:
            subject = "📅 Interview Invitation - Next Steps"
            
            # Email template
            template = Template("""
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #2c5aa0;">Interview Invitation</h2>
                    
                    <p>Dear {{ student_name }},</p>
                    
                    <p>Congratulations on successfully completing the video submission phase! We have reviewed your video and generated a transcript.</p>
                    
                    <div style="background-color: #f0f8ff; padding: 15px; border-radius: 5px; margin: 20px 0;">
                        <h3 style="color: #2c5aa0; margin-top: 0;">Interview Details:</h3>
                        <ul>
                            <li><strong>Date:</strong> [Interview Date]</li>
                            <li><strong>Time:</strong> [Interview Time]</li>
                            <li><strong>Format:</strong> Online Video Call</li>
                            <li><strong>Duration:</strong> 30-45 minutes</li>
                        </ul>
                    </div>
                    
                    <div style="background-color: #fff3cd; padding: 15px; border-radius: 5px; margin: 20px 0;">
                        <h3 style="color: #856404; margin-top: 0;">Preparation Tips:</h3>
                        <ul>
                            <li>Review your video transcript</li>
                            <li>Prepare to discuss your video content</li>
                            <li>Have questions ready about the program</li>
                            <li>Test your video/audio equipment beforehand</li>
                        </ul>
                    </div>
                    
                    <p>You will receive a calendar invitation with the meeting link shortly.</p>
                    
                    <p>If you have any questions or need to reschedule, please contact us immediately.</p>
                    
                    <p>Best regards,<br>
                    The Interview Committee</p>
                    
                    <hr style="margin: 30px 0; border: none; border-top: 1px solid #eee;">
                    <p style="font-size: 12px; color: #666;">
                        This is an automated message. Please do not reply to this email.
                    </p>
                </div>
            </body>
            </html>
            """)
            
            # Render template
            html_content = template.render(student_name=student_name)
            
            # Send email
            success = self._send_email(student_email, subject, html_content)
            
            if success:
                logger.info(f"Interview email sent successfully to {student_email}")
            else:
                logger.error(f"Failed to send interview email to {student_email}")
            
            return success
            
        except Exception as e:
            logger.error(f"Error sending interview email: {str(e)}")
            return False
    
    def _send_email(self, to_email: str, subject: str, html_content: str) -> bool:
        """Send email using SMTP or SendGrid"""
        try:
            # Try SendGrid first if available
            if self.sg:
                return self._send_via_sendgrid(to_email, subject, html_content)
            
            # Fallback to SMTP
            if self.smtp_username and self.smtp_password:
                return self._send_via_smtp(to_email, subject, html_content)
            
            # Mock sending for development
            logger.warning("No email configuration found. Mock sending email.")
            return self._mock_send_email(to_email, subject)
            
        except Exception as e:
            logger.error(f"Error sending email: {str(e)}")
            return False
    
    def _send_via_sendgrid(self, to_email: str, subject: str, html_content: str) -> bool:
        """Send email via SendGrid"""
        try:
            from_email = Email(self.from_email)
            to_email = To(to_email)
            content = Content("text/html", html_content)
            
            mail = Mail(from_email, to_email, subject, content)
            response = self.sg.send(mail)
            
            return response.status_code in [200, 201, 202]
            
        except Exception as e:
            logger.error(f"SendGrid error: {str(e)}")
            return False
    
    def _send_via_smtp(self, to_email: str, subject: str, html_content: str) -> bool:
        """Send email via SMTP"""
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.from_email
            msg['To'] = to_email
            
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.smtp_username, self.smtp_password)
            
            text = msg.as_string()
            server.sendmail(self.from_email, to_email, text)
            server.quit()
            
            return True
            
        except Exception as e:
            logger.error(f"SMTP error: {str(e)}")
            return False
    
    def _mock_send_email(self, to_email: str, subject: str) -> bool:
        """Mock email sending for development"""
        logger.info(f"Mock sending email to {to_email}: {subject}")
        return True


