import os
import requests

# 增加两个悬浮图标
ICON_URLS = {
    "tab_home.png": "https://img.icons8.com/ios/48/000000/home--v1.png",
    "tab_home_active.png": "https://img.icons8.com/ios-filled/48/4d9bf4/home--v1.png",
    "tab_intro.png": "https://img.icons8.com/ios/48/000000/hospital-room.png",
    "tab_intro_active.png": "https://img.icons8.com/ios-filled/48/4d9bf4/hospital-room.png",
    "tab_profile.png": "https://img.icons8.com/ios/48/000000/user.png",
    "tab_profile_active.png": "https://img.icons8.com/ios-filled/48/4d9bf4/user.png",
    
    # 新增的
    "float_chat.png": "https://img.icons8.com/ios-filled/50/4d9bf4/speech-bubble.png",
    "float_call.png": "https://img.icons8.com/ios-filled/50/4d9bf4/phone.png"
}

def download_icons():
    img_dir = "wechat/images"
    if not os.path.exists(img_dir):
        os.makedirs(img_dir)
    
    for name, url in ICON_URLS.items():
        try:
            print(f"Downloading {name}...")
            r = requests.get(url)
            with open(f"{img_dir}/{name}", 'wb') as f:
                f.write(r.content)
        except Exception as e:
            print(f"Failed to download {name}: {e}")

if __name__ == "__main__":
    download_icons()
