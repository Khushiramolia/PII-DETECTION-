from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

print(pwd_context.hash("admin"))
print(pwd_context.hash("analyst"))
print(pwd_context.hash("auditor"))