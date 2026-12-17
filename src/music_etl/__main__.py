from .create_tables import main as create_main
from .etl import main as etl_main

if __name__ == "__main__":
    create_main()
    etl_main([])
