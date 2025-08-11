import os
import zipfile
import datetime
from apscheduler.schedulers.blocking import BlockingScheduler

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
BACKUP_FOLDER = os.path.join(BASE_DIR, 'backups')

def create_backup():
    now = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    backup_name = f"backup_{now}.zip"
    backup_path = os.path.join(BACKUP_FOLDER, backup_name)
    os.makedirs(BACKUP_FOLDER, exist_ok=True)
    with zipfile.ZipFile(backup_path, 'w') as zipf:
        if os.path.isdir(UPLOAD_FOLDER):
            for filename in os.listdir(UPLOAD_FOLDER):
                file_path = os.path.join(UPLOAD_FOLDER, filename)
                zipf.write(file_path, f"uploads/{filename}")
    print(f"Backup created: {backup_path}")

if __name__ == "__main__":
    scheduler = BlockingScheduler()
    # Backup kila masaa 6 (badilisha value ya hours kama unataka muda tofauti)
    scheduler.add_job(create_backup, 'interval', hours=6)
    print("Automatic backup scheduler started (backup every 6 hours).")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("Scheduler stopped.")