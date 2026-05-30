from order import run_order_consumer


def main():
    print("[workers] Starting order CQRS consumer...")
    run_order_consumer()


if __name__ == "__main__":
    main()
