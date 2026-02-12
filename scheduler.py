import time
import secrets
import string
import paramiko
from database import SessionLocal, WifiConfig

# SET THIS TO True if you are testing with your phone hotspot
# SET THIS TO False if you are using a real OpenWRT router
MOCK_MODE = True 

def rotate_wifi():
    db = SessionLocal()
    try:
        config = db.query(WifiConfig).first()
        
        if not config:
            print("Waiting for SSID to be set on the website...")
            return

        # 1. Generate new random password
        new_pass = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(10))
        ssid_to_set = config.ssid

        if MOCK_MODE:
            # Update only the database so the QR code changes
            # You will have to manually set your phone password to match for now
            config.password = new_pass
            db.commit()
            print(f"[MOCK] Updated DB: SSID={ssid_to_set}, Password={new_pass}")
        else:
            # --- REAL ROUTER LOGIC ---
            try:
                ssh = paramiko.SSHClient()
                ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                
                # Update with your router's SSH credentials
                ssh.connect('192.168.1.1', username='root', password='YourRouterPassword')
                
                # Commands for OpenWRT
                ssh.exec_command(f"uci set wireless.default_radio0.ssid='{ssid_to_set}'")
                ssh.exec_command(f"uci set wireless.default_radio0.key='{new_pass}'")
                ssh.exec_command("uci commit wireless; wifi")
                ssh.close()

                config.password = new_pass
                db.commit()
                print(f"[ROUTER] Updated {ssid_to_set} successfully.")
            except Exception as e:
                print(f"Router Connection Error: {e}")
    
    finally:
        db.close()

if __name__ == "__main__":
    print("WiFi Scheduler Started (5-minute rotation)...")
    while True:
        rotate_wifi()
        time.sleep(300) # Wait 5 minutes