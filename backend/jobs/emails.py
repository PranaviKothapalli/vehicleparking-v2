import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication


SMTP_SERVER_HOST="localhost"
SMTP_SERVER_PORT=1025
SENDER_ADDRESS='vehicleparking@gmail.com'
SENDER_PASSWORD=''

def send_mail(to, sub, message, file=None, html=False):
    try:
        mail_mgs = MIMEMultipart()
        mail_mgs['From'] = SENDER_ADDRESS
        mail_mgs['To'] = to
        mail_mgs['Subject'] = sub

        mail_mgs.attach(MIMEText(message, "html" if html else "plain"))

        if file is not None:
            with open(file, 'rb') as f:
                attach = MIMEApplication(f.read(), _subtype='zip')
                attach.add_header('Content-Disposition', 'attachment', filename=file)
                mail_mgs.attach(attach)

        smtp = smtplib.SMTP(host=SMTP_SERVER_HOST, port=SMTP_SERVER_PORT)
        smtp.send_message(mail_mgs)
        smtp.quit()
        print(f"✅ Email sent to {to} with subject '{sub}'")
    except Exception as e:
        print(f"❌ Failed to send email to {to}. Error: {e}")

