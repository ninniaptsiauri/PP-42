from fastapi import FastAPI
from routers import user_routers, product_routers


app = FastAPI()

app.include_router(user_routers)
app.include_router(product_routers)