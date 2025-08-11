import os
import zipfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
BACKUP_FOLDER = os.path.join(BASE_DIR, 'backups')

def restore_backup(backup_zip_name):
    backup_zip_path = os.path.join(BACKUP_FOLDER, backup_zip_name)
    if not os.path.exists(backup_zip_path):
        print(f"Backup file {backup_zip_path} haipo!")
        return

    # Backup (copy) current uploads before overwriting, for extra safety
    if os.path.exists(UPLOAD_FOLDER):
        old_uploads = UPLOAD_FOLDER + "_old_restore"
        if os.path.exists(old_uploads):
            # Delete any previous old_restore
            import shutil
            shutil.rmtree(old_uploads)
        os.rename(UPLOAD_FOLDER, old_uploads)
        print(f"Backup ya uploads ya sasa imehifadhiwa kama: {old_uploads}")

    # Extract backup zip to root (it will create uploads/)
    with zipfile.ZipFile(backup_zip_path, 'r') as zipf:
        zipf.extractall(BASE_DIR)
    print(f"Restore complete! Mafaili na metadata.txt vimerudishwa kutoka {backup_zip_name}")

if __name__ == "__main__":
    # Toa list ya backups zip zilizopo, user achague ipi atumie
    available_backups = [f for f in os.listdir(BACKUP_FOLDER) if f.endswith('.zip')]
    if not available_backups:
        print("Hakuna backup zip yoyote kwenye folder la backups/")
        exit(1)

    print("Backups zip zilizopo:")
    for idx, fname in enumerate(available_backups):
        print(f"{idx+1}. {fname}")
    choice = input("Chagua namba ya backup ya kurestore: ")
    try:
        idx = int(choice) - 1
        backup_zip = available_backups[idx]
        restore_backup(backup_zip)
    except (IndexError, ValueError):
        print("Umechagua vibaya!")