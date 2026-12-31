from pwdlib import PasswordHash

password_context = PasswordHash.recommended()

def password_hash(password: str):
  return password_context.hash(password)

def password_verify(plain_password: str, hashed_password: str):
  return password_context.verify(plain_password, hashed_password)