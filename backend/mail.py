import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication

# mailhog runs on port 1025, open http://localhost:8025 to see the mails
SMTP_HOST = "localhost"
SMTP_PORT = 1025
FROM_EMAIL = "noreply@trekmate.com"


def send_mail(to, subject, html, file_path=None):
    msg = MIMEMultipart()
    msg["From"] = FROM_EMAIL
    msg["To"] = to
    msg["Subject"] = subject
    msg.attach(MIMEText(html, "html"))

    # agar file di hai toh attach kar do (csv ke liye)
    if file_path:
        with open(file_path, "rb") as f:
            part = MIMEApplication(f.read())
        file_name = file_path.replace("\\", "/").split("/")[-1]
        part["Content-Disposition"] = f'attachment; filename="{file_name}"'
        msg.attach(part)

    server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
    server.send_message(msg)
    server.quit()
