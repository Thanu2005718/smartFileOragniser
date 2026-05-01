# utils/email_report.py
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from loguru import logger

class EmailReporter:
    def __init__(self, sender_email: str, sender_password: str):
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587

    def send_report(
        self,
        receiver_email: str,
        files_organized: int,
        duplicates_removed: int,
        space_saved: float,
        folder_path: str
    ):
        """Send organization report via email."""
        try:
            # Create email
            msg = MIMEMultipart("alternative")
            msg["Subject"] = (
                f"📊 Smart File Organizer Report — "
                f"{datetime.now().strftime('%Y-%m-%d')}"
            )
            msg["From"] = self.sender_email
            msg["To"] = receiver_email

            # Create HTML email body
            html_body = f"""
            <html>
            <body style="font-family: Arial, sans-serif;
                         background-color: #f4f4f4;
                         padding: 20px;">

                <div style="background-color: white;
                            padding: 30px;
                            border-radius: 10px;
                            max-width: 600px;
                            margin: auto;">

                    <h1 style="color: #2196F3;">
                        🗂️ Smart File Organizer
                    </h1>
                    <h2 style="color: #555;">
                        Daily Organization Report
                    </h2>
                    <p style="color: #777;">
                        {datetime.now().strftime('%B %d, %Y at %I:%M %p')}
                    </p>

                    <hr style="border: 1px solid #eee;">

                    <h3 style="color: #333;">📊 Summary</h3>

                    <table style="width: 100%;
                                  border-collapse: collapse;">
                        <tr style="background-color: #2196F3;
                                   color: white;">
                            <th style="padding: 10px;
                                       text-align: left;">
                                Metric
                            </th>
                            <th style="padding: 10px;
                                       text-align: left;">
                                Value
                            </th>
                        </tr>
                        <tr style="background-color: #f9f9f9;">
                            <td style="padding: 10px;">
                                📦 Files Organized
                            </td>
                            <td style="padding: 10px;">
                                <strong>{files_organized}</strong>
                            </td>
                        </tr>
                        <tr>
                            <td style="padding: 10px;">
                                🗑️ Duplicates Removed
                            </td>
                            <td style="padding: 10px;">
                                <strong>{duplicates_removed}</strong>
                            </td>
                        </tr>
                        <tr style="background-color: #f9f9f9;">
                            <td style="padding: 10px;">
                                💾 Space Saved
                            </td>
                            <td style="padding: 10px;">
                                <strong>{space_saved:.2f} KB</strong>
                            </td>
                        </tr>
                        <tr>
                            <td style="padding: 10px;">
                                📁 Folder Organized
                            </td>
                            <td style="padding: 10px;">
                                <strong>{folder_path}</strong>
                            </td>
                        </tr>
                    </table>

                    <hr style="border: 1px solid #eee;">

                    <p style="color: #777; font-size: 12px;">
                        This report was automatically generated
                        by Smart File Organizer.
                    </p>

                </div>
            </body>
            </html>
            """

            # Attach HTML body
            msg.attach(MIMEText(html_body, "html"))

            # Send email
            with smtplib.SMTP(
                self.smtp_server, self.smtp_port
            ) as server:
                server.starttls()
                server.login(
                    self.sender_email, self.sender_password
                )
                server.sendmail(
                    self.sender_email,
                    receiver_email,
                    msg.as_string()
                )

            logger.success(f"Report sent to {receiver_email}!")
            return True

        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False

    def test_connection(self) -> bool:
        """Test email connection."""
        try:
            with smtplib.SMTP(
                self.smtp_server, self.smtp_port
            ) as server:
                server.starttls()
                server.login(
                    self.sender_email, self.sender_password
                )
            logger.success("Email connection successful!")
            return True
        except Exception as e:
            logger.error(f"Email connection failed: {e}")
            return False