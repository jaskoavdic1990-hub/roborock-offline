cat << 'EOF' > /usr/share/roborock-offline/get_key.py
#!/usr/bin/env python3
import asyncio
import sys
from roborock.web_api import RoborockApiClient

EU_BASE_URL = "https://roborock.com"

async def main():
    print("\n==============================================")
    print("   Roborock account login (EU Server + 2FA)")
    print("==============================================")
    
    email = input("Roborock email: ").strip()
    if not email:
        print("Email required.")
        sys.exit(1)

    # Explicitly target the European Roborock cloud server
    api = RoborockApiClient(username=email, base_url=EU_BASE_URL)

    try:
        print(f"\nSending verification code via EU server to {email}...")
        await api.request_code()
        code = input("Enter the 6-digit code from your email: ").strip()
        user_data = await api.code_login(code)

        devices = []
        for method_name in ["get_home_data_v3", "get_home_data_v2", "get_home_data"]:
            if hasattr(api, method_name):
                try:
                    home_data = await getattr(api, method_name)(user_data)
                    found = home_data.get_all_devices()
                    if found:
                        devices = found
                        break
                    if getattr(home_data, "received_devices", None):
                        devices = home_data.received_devices
                        break
                except Exception as inner_e:
                    print(f"Note: {method_name} failed ({inner_e})")
    except Exception as e:
        print(f"Login or fetch error: {e}")
        sys.exit(1)

    if not devices:
        print("\nNo devices found on the EU Roborock server.")
        print("Verify the robot is paired in the Roborock app (not Xiaomi Mi Home).")
        sys.exit(1)

    selected = devices[0]
    if len(devices) > 1:
        print(f"\nFound {len(devices)} devices:")
        for i, d in enumerate(devices):
            print(f"   {i+1}. {d.name} (ID: {d.duid})")
        idx = int(input(f"\nSelect device number (1-{len(devices)}): ")) - 1
        selected = devices[idx]
    else:
        print(f"Found 1 device: {selected.name}")

    print(f"\nKey extracted successfully for: {selected.name}")
    
    with open("/tmp/roborock_key.env", "w") as f:
        f.write(f"ROBOROCK_KEY='{selected.local_key}'\n")
        f.write(f"ROBOROCK_DUID='{selected.duid}'\n")
        f.write(f"ROBOROCK_NAME='{selected.name}'\n")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nAborted.")
        sys.exit(1)
EOF
chmod +x /usr/share/roborock-offline/get_key.py
