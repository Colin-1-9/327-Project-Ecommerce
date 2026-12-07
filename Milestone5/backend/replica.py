# replica.py

class InventoryService:
    def __init__(self):
        self.inventory = {
            "Sticker": 20,
            "Hat": 10,
            "Dining Chairs": 8,
            "Recliner": 5
        }

    def purchase(self, product, quantity=1):

        if product not in self.inventory:
            return False

        if self.inventory[product] < quantity:
            return False

        self.inventory[product] -= quantity
        return True

    def get_inventory(self):
        return self.inventory.copy()


class Replica:
    def __init__(self, name):
        self.name = name
        self.inventory = {}

    def synchronize(self, inventory):
        self.inventory = inventory.copy()

    def get_inventory(self):
        return self.inventory.copy()

    def purchase(self, product, quantity=1):

        if product not in self.inventory:
            return False

        if self.inventory[product] < quantity:
            return False

        self.inventory[product] -= quantity
        return True


class ReplicationManager:

    def __init__(self):

        self.primary = InventoryService()

        self.replica_1 = Replica("Replica 1")
        self.replica_2 = Replica("Replica 2")

        self.primary_online = True

        self.replicate()

    def replicate(self):

        inventory = self.primary.get_inventory()

        self.replica_1.synchronize(inventory)
        self.replica_2.synchronize(inventory)

        print("\nReplication Successful")
        print("Replica 1 synchronized")
        print("Replica 2 synchronized")

    def checkout(self, product):

        active_inventory = (
            self.primary
            if self.primary_online
            else self.replica_1
        )

        print(f"\nCheckout Request: {product}")

        success = active_inventory.purchase(product)

        if success:

            print(
                f"Purchase successful. "
                f"{product} stock updated."
            )

            # Normal operation
            if self.primary_online:
                self.replicate()

            # Failover operation
            else:

                # Synchronize backup replica
                self.replica_2.synchronize(
                    self.replica_1.get_inventory()
                )

                print("Replica 2 synchronized from Replica 1")

        else:

            print(
                f"Purchase failed. "
                f"{product} unavailable."
            )

    def fail_primary(self):

        print("\nFAULT DETECTED")
        print("Primary Service Failed")

        self.primary_online = False

        print("Failover Initiated")
        print("Replica 1 promoted to Active Service")

    def show_status(self):

        print("\n=== SYSTEM STATUS ===")

        if self.primary_online:
            print("Primary: ONLINE")
        else:
            print("Primary: OFFLINE")

        print("\nInventory")

        inventory = (
            self.primary.get_inventory()
            if self.primary_online
            else self.replica_1.get_inventory()
        )

        for product, stock in inventory.items():
            print(f"{product}: {stock}")

        print("\nReplica 1")
        print(self.replica_1.get_inventory())

        print("\nReplica 2")
        print(self.replica_2.get_inventory())


def main():

    system = ReplicationManager()

    system.show_status()

    print("\n--- TRANSACTION ---")

    system.checkout("Hat")

    system.show_status()

    print("\n--- FAILURE TEST ---")

    system.fail_primary()

    system.show_status()

    print("\n--- FAILOVER TEST ---")

    system.checkout("Sticker")

    system.show_status()


if __name__ == "__main__":
    main()
