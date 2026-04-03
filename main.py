from data_access import DataAccessLayer
from business_logic import BusinessLogicLayer
from presentation import PresentationLayer

def main():
    data_layer = DataAccessLayer()
    business_layer = BusinessLogicLayer(data_layer)
    presentation_layer = PresentationLayer(business_layer)
    presentation_layer.run()

if __name__ == "__main__":
    main()