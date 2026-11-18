peers = ["P1", "P2", "P3"]
requests = {"P1": (1, "P1"), "P2": (1, "P2")}  # (Lamport time, peer ID)
stock = 1
deferred = {peer: [] for peer in peers}

print("Both buyers request the final item at timestamp 1")

# Each peer handles the other peers' requests. Earlier (timestamp, ID) wins.
for receiver in peers:
    for sender, priority in requests.items():
        if sender == receiver:
            continue
        own_request = requests.get(receiver)
        if own_request is not None and own_request < priority:
            deferred[receiver].append(sender)
            print(f"{receiver}: defers REPLY to {sender}")
        else:
            print(f"{receiver}: sends REPLY to {sender}")

# A requester enters after all required replies arrive; the lower-priority
# requester waits for the deferred reply from the winner.
for peer in sorted(requests, key=requests.get):
    print(f"{peer}: enters inventory critical section")
    if stock > 0:
        stock -= 1
        print(f"{peer}: purchase succeeds; stock is now {stock}")
    else:
        print(f"{peer}: purchase rejected; stock is {stock}")
    print(f"{peer}: leaves inventory critical section")
    for waiting_peer in deferred[peer]:
        print(f"{peer}: sends deferred REPLY to {waiting_peer}")
