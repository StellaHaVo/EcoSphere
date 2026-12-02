"""Input helpers for the EcoSphere simulator."""


def begPreyPop():
    '''Asks the user for the beginning prey population and ensures it is 0 or a positive whole number.'''
    while True:
        startingPop = input('Enter the starting prey population: ').strip()
        if startingPop.startswith('-') and startingPop[1:].isdigit():
            print("Population cannot be negative. Enter zero or a positive whole number like 20")
            continue
        elif startingPop.isdigit():
            return int(startingPop)
        else:
            print('Invalid input. Enter 0 or a positive whole number like 4, 20, or 60')


def begPredatorPop():
    '''Asks the user for the beginning predator population and ensures it is 0 or a positive whole number.'''
    while True:
        startingPop = input('Enter the starting predator population: ').strip()
        try:
            predatorCount = int(startingPop)
        except ValueError:
            print('Invalid input. Enter 0 or a positive whole number like 4, 20, or 60')
            continue

        if predatorCount < 0:
            print("Population cannot be negative. Enter zero or a positive whole number like 20")
            continue
        return predatorCount


# Optional standalone test. This guard prevents an extra prompt on import.
if __name__ == "__main__":
    print(begPredatorPop())
