import cloudinary
import cloudinary.uploader
import cloudinary.api

cloudinary.config(
    cloud_name="dmhnfoc9i",
    api_key="968937366668172",
    api_secret="njWCbL0HBD6EV7Az_GKeVMCIM9c"
)

def upload_avatar_to_cloudinary(file):
    try:
        # Upload lên folder 'tickethub_avatars' trên cloudinary
        upload_result = cloudinary.uploader.upload(file, folder="tickethub_avatars")
        return upload_result.get("secure_url") # Trả về cái link ảnh https://...
    except Exception as e:
        print("Lỗi up ảnh:", e)
        return "https://default-avatar.com/user.png" # Lỗi thì cho xài avatar mặc định