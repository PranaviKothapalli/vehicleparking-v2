from celery import Celery
from backend.app import app as flask_app


# Configure Celery with Redis broker (use port 6379 for consistency)
celery = Celery(
    "Application Tasks",
    broker='redis://localhost:6379/0',
    backend='redis://localhost:6379/0',
    include=['backend.jobs.tasks']
)

# Optional: Add other configurations
celery.conf.task_serializer = 'json'
celery.conf.result_serializer = 'json'
celery.conf.accept_content = ['json']
celery.conf.timezone = 'Asia/Kolkata'
celery.conf.enable_utc = True

class ContextTask(celery.Task):
    def __call__(self, *args, **kwargs):
        with flask_app.app_context():
            return self.run(*args, **kwargs)

# Set the custom task class
celery.Task = ContextTask

# Make celery app available for import
app = celery

# Example task (you can add your actual tasks here)
# @celery.task
# def sample_task(message):
#     """Sample task that runs within Flask app context"""
#     return f"Task completed: {message}"

# Make celery app available for import
app = celery