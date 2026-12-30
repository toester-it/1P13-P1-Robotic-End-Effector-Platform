# !/usr/bin/env python3
# coding: utf-8
# --------------------------------------------------------------------------------

import sys

sys.path.append("../")

from time import sleep
from Common.qarm_interface_wrapper import *

GRIPPER_IMPLEMENTATION = 1
arm = QArmInterface(GRIPPER_IMPLEMENTATION)
scan_barcode = BarcodeScanner.scan_barcode


## Importing

import bcrypt
import turtle
import random


## Constants
STORE_NAME = "1P13 Warehouse"
TAX_RATE = 0.13
MIN_DISCOUNT = 5
MAX_DISCOUNT = 50
RECEIPT_WIDTH = 31

GREEN = "\033[92m"
YELLOW = "\033[93m"
BOLD = "\033[1m"
RESET = "\033[0m"

SCREEN_WIDTH = 450
WINDOW_TITLE = "Customer Summary"
X1= -200
X2 = 180

## individual functions


def sign_up():
    '''
    Code written by: Sally Shi

    Creates a warehouse for a collection of account with a unique userid and secure password. The information is stored in csv. Userids that already exist will be rejected and asked to create another. Passwords must be at least 6 characters and contain at least one uppercase letter, one lowercase letter, one digit, and one symbol from this set: !.@#$%^&*()_[]. Passwords are stored in encrypted form in users.csv.

    Parameters: None
    Return Value: None
    '''
    while True: #Keeps asking for UserID until a valid one is entered
        user_id = input("Please enter your id:")
        if user_id == "":
            print("ID cannot be empty") #A userID cannot be an empty string
            continue
        if "," in user_id:
            print("User id cannot contain commas.") #If a user ID contained commas, it would break the way that strings are read.
            continue

        file = open("users.csv", "r")
        exists = False
        for line in file:
            match = line.strip().split(",")
            if match[0] == user_id:
                exists = True
                break
        file.close()

        if exists:
            print("User already exists! Please input a new user id!")
            continue

        break   # only break once we know the ID is well-formatted and unique


    valid_password = False

    while valid_password == False:
        user_password = input("Please input a password:")

        if len(user_password) < 6:
            print("Password must contain at least 6 characters.")

        else:
            symbol = "!.@#$%^&*()_[]"
            has_upper = False
            has_lower = False
            has_symbol = False
            has_digit = False

            for char in user_password:
                if char.isupper():
                    has_upper = True
                elif char.islower():
                    has_lower = True
                elif char.isdigit():
                    has_digit = True
                elif char in symbol:
                    has_symbol = True

            if not has_upper:
                print("Password must contain an uppercase letter.")
            elif not has_lower:
                print("Password must contain a lowercase letter.")
            elif not has_digit:
                print("Password must contain a digit.")
            elif not has_symbol:
                print("Password must contain a symbol.")
            else:
                print("Valid password!")
                valid_password = True

    # Hash the password
    hash = bcrypt.hashpw(user_password.encode("utf-8"),bcrypt.gensalt()).decode("utf-8")

    # Save user ID and hashed password
    file = open("users.csv", "a")
    file.write(user_id + "," + hash + "\n")
    file.close()

    print("Account created successfully!")

def authenticate():
    '''
    Code written by: Austin Poulose

    This function logs the user in, asks the user if they have an account, and if not, it calls sign_up() to create an account for the user before authenticating.

    Parameter: None
    Return:userid (string)
    '''
    while True:
        x = input("Do you have an account? (yes or no): ")
        if x == "yes":
            break
        elif x == "no":
            sign_up() #Goes back to signup to let the user create an account
            break
        else:
            print("Please enter 'yes' or 'no'.")
    while True:
        file = open("users.csv")
        u = input("Enter username:")
        for line in file:
            word = line.strip().split(",") #Split the line into a list: [username, hashed_password]
            if str(word[0]) == u: #Check if the first item matches the entered username
                print("Userid match.")
                while str(word[0]) == u:
                    password = input("Enter password:")
                    if bcrypt.checkpw(password.encode("utf-8"), word[1].encode("utf-8")) == True: #Encrypt the entered password and compare it to the one in the CSV
                        print("Userid and password match. Sign in is successful.")
                        file.close()
                        return u
                    else:
                        print("Password does not match") #Keeps looping until a valid password is entered
        print("No match")
        file.close()



def lookup_products(products):
    '''
    Code written by: Lincoln Boronka

    This function is used to read from the csv file and return the product list with price that match a scanned list. If the user scans an invalid product, an error message will be printed and the product will be skipped.

    Parameters: products: passes in the products that needs to be checked with product.csv
    Return Value: 2D list of products: [[name, price], ...] <-this is a list of approved, existing products
    '''
    products_list = products.split() #Split the input string by spaces into a list of individual product names

    result = [] #Initalize an empty list

    for product in products_list:
        file = open("products.csv") #Looks in the products.csv file to look for products
        product_found = False
        for line in file:
            line = line.strip()
            if line == "":
                continue
            combo = line.split(",")

            if combo[0] == product: #Checks if the first item in a row is a product name, if it is, then it's attributes like name and price are added to the result list
                result.append(combo)
                product_found = True
                break
        if product_found == False:
            print(f"{product} not found")
        file.close()


    return result

def complete_order(userid, product_list):
    """
        Code written by: Azim Reaz

        Prints a receipt for an order and saves it to orders.csv.
        Parameters: userid (string), product_list (list of [name, price]).
        Returns: None.
        Outputs: a printed receipt, the user's order count, and a new line in orders.csv containing the order's details.
    """

    #Calculate the subtotal
    subtotal = 0
    for product in product_list:
        subtotal += float(product[1])

    # Apply a random discount
    discount_percent = random.randint(MIN_DISCOUNT, MAX_DISCOUNT)
    discount = subtotal * discount_percent / 100
    discounted_total = subtotal - discount

    # Calculate the tax and final total
    tax = discounted_total * TAX_RATE
    total = discounted_total + tax

    # Print the receipt header
    print()
    print("=" * RECEIPT_WIDTH)
    print(BOLD + f"{STORE_NAME:^31}" + RESET)
    print("=" * RECEIPT_WIDTH)
    print(f"Customer: {userid}")
    print("-" * RECEIPT_WIDTH)

    # Print each product and its price
    for product in product_list:
        print(f"{product[0]:20}${float(product[1]):10.2f}")

    # Print the totals
    discount_label = "Discount (" + str(discount_percent) + "%)"
    print("-" * RECEIPT_WIDTH)
    print(f"{'Subtotal':20}${subtotal:10.2f}")
    print(GREEN + f"{discount_label:20}${discount:10.2f}" + RESET)
    print(f"{'Tax (13%)':20}${tax:10.2f}")
    print("=" * RECEIPT_WIDTH)
    print(BOLD + f"{'TOTAL':20}${total:10.2f}" + RESET)
    print("=" * RECEIPT_WIDTH)
    print()

    # Save the order to orders.csv
    order_data = [userid, f"{total:.2f}"]
    for product in product_list:
        order_data.append(str(product[0]))

    file = open("orders.csv", "a")
    file.write(",".join(order_data) + "\n")
    file.close()

    # Count this user's orders
    order_count = 0
    file = open("orders.csv","r")
    for line in file:
        order = line.strip().split(",")
        if order[0] == userid:
            order_count += 1
    file.close()

    # Print the order count
    print(YELLOW + f"You have placed {order_count} orders so far!" + RESET)

def customer_summary(userid):
    """
        Code written by: Rebecca Wang

    Takes in the userid as a parameter and reads from the orders.csv file to find what the user's order history and prints out a formatted receipt showing the user's userid, total spent, total orders, and products ordered along with quantity.

        Parameter: UserID
        Return: None.
    """
    screen = turtle.Screen()
    screen.title(WINDOW_TITLE)
    t = turtle.Turtle()

    screen.tracer(0)
    total_orders = 0
    total_spent = 0.0
    screen_height = 320
    all_products_list = []
    file = open("orders.csv", 'r')

    for line in file:
        row = line.strip().split(',') #Split the rows by commas
        row = [item.strip() for item in row]

        # Makes sure the row has at least a userid and a cost
        if len(row) >= 2:
            current_user = row[0]
            cost = row[1]

            # Checks if a specific order belongs to the user who logged in
            if current_user == userid:
                total_orders += 1
                total_spent += float(cost)

                # Everything from index 2 onwards is a product
                products = row[2:]
                for product in products:
                    if product != "":
                        all_products_list.append(product)

    file.close()
    unique_products = [] #A list of just the product names, a product in unique_products[i] will have a it's quantity found in quantity_list[i]
    quantity_list = []

    for product in all_products_list: #looks through each product entry in all_products_list
        found = False
        for i in range(len(unique_products)):
            if unique_products[i] == product: #If a product occurs multiple times in all_products_list, it means a repeated product was found, therefore it's quantity increases by 1 for how many times it repeats
                quantity_list[i] = quantity_list[i] + 1
                found = True
                break

        if found == False:
            unique_products.append(product) #If a product is not in unique_products list, then it's added and given the value 1 in quantity_list
            quantity_list.append(1)
    screen_height += 40 * len(unique_products) #Makes the length of the list depend on the amout of unique products present
    turtle.setup(SCREEN_WIDTH, screen_height)

    #Formatted Receipt
    screen.bgcolor("FloralWhite")
    t.up()
    t.hideturtle()
    t.goto(0,screen_height//2 - 75)
    t.write("Receipt", align = "center", font = ("Arial", 35, "bold"))
    t.goto(0,screen_height//2 - 130)
    t.write("===============================", align = "center", font = ("Arial", 35, "bold"))

    t.goto(X1,screen_height//2 - 155)
    t.write(f"UserID:", align = "left", font = ("Arial", 20, "normal"))
    t.goto(X2,screen_height//2 - 155)
    t.write(f"{userid}", align = "right", font = ("Arial", 20, "italic" ))

    t.goto(X1,screen_height//2 - 200)
    t.write(f"Total Orders:", align = "left", font = ("Arial", 20, "normal"))
    t.goto(X2,screen_height//2 - 200)
    t.write(f"{total_orders}", align = "right", font = ("Arial", 20, "italic" ))

    t.goto(X1,screen_height//2 - 245)
    t.write(f"Total Spent:", align = "left", font = ("Arial", 20, "normal"))
    t.goto(X2,screen_height//2 - 245)
    t.write(f"${total_spent:.2f}", align = "right", font = ("Arial", 20, "italic" ))

    t.goto(0,screen_height//2 - 280)
    t.write("----------------------------------", align = "center", font = ("Arial", 35, "bold"))
    t.right(90)
    t.pensize(5)
    t.goto(120,screen_height//2 - 260)
    t.down()
    t.goto(120,-screen_height//2)
    t.up()
    t.goto(-210,screen_height//2 - 290)
    t.write("Product(s) ordered", align = "left", font = ("Arial", 15, "italic"))
    t.goto(210,screen_height//2 - 290)
    t.write("Quantity", align = "right", font = ("Arial", 15, "italic"))

    y = screen_height//2 - 330
    for i in range(len(unique_products)):
        t.goto(X1,y)
        t.write(f"{unique_products[i]} :", align = "left", font = ("Arial", 20, "normal" ))
        t.goto(X2,y)
        t.write(f"{quantity_list[i]}", align = "right", font = ("Arial", 20, "italic" ))
        y -= 40
    screen.update()
    screen.exitonclick()


##Team functions (Pack_products & main)
def pack_products(product_list):
    '''
        Team Function
    Takes in a nested list of products and reads the first entry within each list and carries out a set of actions to pack the product.

    Parameter: product_list: the specific items that need to be picked up.
    Return: None
    '''
    arm.home()
    sleep(3)
    for entry in product_list: #Reads the first entry (contains the product name) within each list of the nested list
        if entry[0] == "Sponge":
            sleep(1)
            arm.rotate_gripper(-35) #Makes sure the gripper is fully open before trying to grab anything. Needs to open fully consistently before grabbing each object.
            sleep(1)
            arm.set_arm_position([0.6061654818408535, 0.17936472202887382, 0.11189417725632128]) #Moves to the sponge's position
            sleep(2)
            arm.rotate_gripper(70) #Grabs the sponge
            sleep(2)
            arm.rotate_shoulder(-30) #Begins moving to packing zone
            sleep(2)
            arm.rotate_base(-120)
            sleep(2)
            arm.rotate_shoulder(-25)
            sleep(1)
            arm.rotate_elbow(65)
            sleep(1)
            arm.rotate_gripper(-35) #Drops off the sponge at the packing zone
            arm.home()
            print("Sponge has been packed.")
        elif entry[0] == "Bottle":
            sleep(1)
            arm.rotate_gripper(-35) #Makes sure the gripper is fully open before trying to grab anything
            sleep(1)
            arm.set_arm_position([0.5961181216392377, 0.12193659903624063, 0.10308537524215083]) #Moves to the bottle's position
            sleep(2)
            arm.rotate_gripper(100) #Grabs the bottle
            sleep(2)
            arm.rotate_shoulder(-30) #Begins moving to packing zone
            sleep(2)
            arm.rotate_base(-110)
            sleep(2)
            arm.rotate_shoulder(-15)
            sleep(1)
            arm.rotate_elbow(55)
            sleep(1)
            arm.rotate_gripper(-35) #Drops off the bottle at the packing zone
            arm.home()
            print("Water Bottle has been packed.")
        elif entry[0] == "Rook":
            sleep(1)
            arm.rotate_gripper(-35) #Makes sure the gripper is fully open before trying to grab anything
            sleep(1)
            arm.set_arm_position([0.5986621490340887, 0.049253667096808104, 0.07074300742171133]) #Moves to the rook's position
            sleep(3)
            arm.rotate_gripper(135) #Grabs the rook
            sleep(3)
            arm.rotate_shoulder(-30)
            sleep(2)
            arm.rotate_gripper(10) #Tighten the gripper's grip. We found that tightening the grip after lifting it up stopped the rook from dropping before it reaches the packing zone.
            sleep(2)
            arm.rotate_base(-110) #Begins moving to the packing zone
            sleep(2)
            arm.rotate_shoulder(-20)
            sleep(1)
            arm.rotate_elbow(55)
            sleep(1)
            arm.rotate_gripper(-35) #Drops off the rook at the packing zone
            arm.home()
            print("Rook has been packed.")
        elif entry[0] == "D12":
            sleep(1)
            arm.rotate_gripper(-105) #Makes sure the gripper is fully open before trying to grab anything
            sleep(1)
            arm.rotate_gripper(15) #Slightly closes the to make it fit within the gap between objects
            sleep(1)
            arm.set_arm_position([0.5816221230669014, -0.01740728788607112, 0.0646029032803006]) #Moves to the D12's position
            sleep(2)
            arm.rotate_gripper(85) #Grabs the D12
            sleep(2)
            arm.rotate_shoulder(-30) #Begins moving to the packing zone
            sleep(2)
            arm.rotate_base(-100)
            sleep(2)
            arm.rotate_shoulder(-25)
            sleep(1)
            arm.rotate_elbow(55)
            sleep(1)
            arm.rotate_gripper(-35) #Drops off the D12 at the packing zone
            arm.home()
            print("D12 (dice) has been packed.")
        elif entry[0] == "WitchHat":
            sleep(1)
            arm.rotate_gripper(-55) #Makes sure the gripper is fully open before trying to grab anything.
            sleep(1)
            arm.rotate_gripper(25) #Slightly closes the to make it fit within the gap between objects
            arm.set_arm_position([0.5893697981756312, -0.06949862762992062, 0.08669086984892757]) #Moves to the witch hat's position
            sleep(3)
            arm.rotate_gripper(115) #Grabs the witch hat
            sleep(2)
            arm.rotate_shoulder(-30) #Begins moving to the packing zone
            sleep(2)
            arm.rotate_base(-100)
            sleep(2)
            arm.rotate_shoulder(-25)
            sleep(1)
            arm.rotate_elbow(50)
            sleep(1)
            arm.rotate_gripper(-35) #Drops off the witch hat at the packing zone
            arm.home()
            print("Witch Hat has been packed.")
        elif entry[0] == "Bowl":
            sleep(1)
            arm.rotate_gripper(-55) #Makes sure the gripper is fully open before trying to grab anything
            sleep(1)
            arm.set_arm_position([0.5932999713216043, -0.149135530871725, 0.06873891326834622]) #Goes to the bowl
            sleep(2)
            arm.set_arm_position([0.47291700751114585, -0.29400008875742706, 0.2265537154391677])#Move to the right and up simulatenously to flip over the bowl
            sleep(2)
            arm.home()
            sleep(1)
            arm.set_arm_position([0.5932999713216043, -0.149135530871725, 0.06873891326834622]) #Go back to the bowl to pick it up
            sleep(2)
            arm.rotate_gripper(95)
            sleep(2)
            arm.rotate_shoulder(-30)
            sleep(2)
            arm.rotate_base(-86)
            sleep(2)
            arm.rotate_shoulder(-25)
            sleep(1)
            arm.rotate_elbow(55)
            sleep(1)
            arm.rotate_gripper(-60) #Drops off the bowl at the packing zone
            arm.home()
            print("Bowl has been packed.")
        else:
            print("That is not a valid item.")

    print("All products have been packed.")

def main():
    '''
        Team Function
    Assembles all individual functions and runs the entire code. Ensures that all functions work seamlessly and perfects the logic to allow for smooth operation:
    Parameter:None
    Return:None
    '''
    file = open("users.csv", "a") #If users.csv doesn't exist, this creates users.csv
    file.close()

    print("Hello user, welcome to our Q-Arm product packing system.")
    while True: #Loop until user inputs valid authentication information
        user_id = authenticate()
        if user_id:
            break

    bar_code = scan_barcode()
    product_list = lookup_products(bar_code)

    if len(product_list) >= 1: #means valid product was found and loaded into product_list by look_up function
        pack_products(product_list)
        complete_order(user_id, product_list)
        customer_summary(user_id)
    else:
        print("No valid product was scanned.")

## Execute
main()


#STUDENT CODE ENDS
arm.end_arm_connection()
