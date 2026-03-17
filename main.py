from fastapi import FastAPI
import uvicorn
import uuid

app = FastAPI()


class Wallet:
    def __init__(self, operation=None):
        self.operation = operation
        self.balance = 100

    def get_balance(self):
        return self.balance

    def apply_operation(self):
        return self.balance


@app.get("/api/v1/wallets/{wallet_uuid}")
async def get_balance(wallet_uuid: uuid.UUID):
    wallet = Wallet()
    return {"balance": wallet.get_balance()}

@app.post("/api/v1/wallets/{wallet_uuid}/operation")
async def change_balance(wallet_uuid: uuid.UUID, operation):
    wallet = Wallet(operation)
    new_balance = wallet.apply_operation()
    return {"new_balance": new_balance}


if __name__=="__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)