
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "OpsGuard_AI_Demo_Dataset.xlsx"


def load_data():
    orders = pd.read_excel(DATA_PATH, sheet_name="Orders")
    inventory = pd.read_excel(DATA_PATH, sheet_name="Inventory")
    settings = pd.read_excel(DATA_PATH, sheet_name="Settings")

    return orders, inventory, settings


if __name__ == "__main__":
    orders, inventory, settings = load_data()

    print("=== OPSGUARD AI ===")
    print("Data loaded successfully!")
    print("Total Orders:", len(orders))
    print("Total Products:", len(inventory))

    print("\n=== ORDERS DATA ===")
    print(orders.head())

    print("\n=== INVENTORY DATA ===")
    print(inventory.head())
