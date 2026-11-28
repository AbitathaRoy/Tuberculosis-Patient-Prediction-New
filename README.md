## Dataset Setup (DVC + Google Drive)

This project uses [DVC](https://dvc.org) to version control datasets stored on Google Drive. Because this repository is public, the OAuth credentials required to pull the data are not committed to Git.

### Prerequisites
1. **Teammate Access:** If you are a teammate, **contact me directly** with your Gmail address so I can:
   - Add you as an approved Test User on the Google Cloud OAuth app.
   - Share the Google Drive dataset folder with your account.
   - Send you the `gdrive_client_id` and `gdrive_client_secret`.
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   *(If you are on Windows and run into DNS or encoding issues with DVC, run `pip uninstall aiodns -y` and set `$env:PYTHONUTF8=1` in PowerShell.)*

### Pulling the Dataset

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd Tuberculosis-Patient-Prediction-New
   ```

2. **Check the configured DVC remote name:**
   ```bash
   dvc remote list
   ```

3. **Add the credentials locally** (stored in `.dvc/config.local`, which is automatically gitignored—replace `<remote_name>` with the name shown above):
   ```bash
   dvc remote modify --local <remote_name> gdrive_client_id "<CLIENT_ID>"
   dvc remote modify --local <remote_name> gdrive_client_secret "<CLIENT_SECRET>"
   ```

4. **Download the dataset:**
   ```bash
   dvc pull
   ```
   A browser window will open—sign in with your approved Gmail account, click **Continue** on the unverified test app prompt, and grant Drive access to download the files into `data/`.
