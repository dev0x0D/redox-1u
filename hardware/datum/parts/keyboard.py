from datum.build import part
from lib.redox import carrier,tray

@part('BaseL',color='#50848a',print_up='+Z')
def base_l():return tray('L')
@part('BaseR',color='#50848a',print_up='+Z')
def base_r():return tray('R')


@part('CarrierL',color='#92c3c6',print_up='-Z')
def carrier_l():return carrier('L')
@part('CarrierR',color='#92c3c6',print_up='-Z')
def carrier_r():return carrier('R')
