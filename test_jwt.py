from security import create_access_token, decode_access_token

token = create_access_token(1)

print("JWT generated successfully")

payload = decode_access_token(token)

print("Decoded payload:", payload)