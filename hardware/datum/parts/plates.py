from datum.build import part
from lib.redox import plate

@part("PlateL", print_up="-Z", color="#647799")
def left():return plate('L')

@part("PlateR", print_up="-Z", color="#647799")
def right():return plate('R')
