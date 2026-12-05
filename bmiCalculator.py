print("welcome to bmi calcilator")
h=float(input("enter your height "))
w=float(input("enter your weight"))
bmi= w/(h*h)
print("your bmi is",bmi)
if bmi <18.5:
    print("you are underweight")
elif bmi>18.5 and bmi<24.9:
    print("your are normal")
elif bmi>25.0 and bmi<29.9:
    print("you are overweight") 
elif bmi>30.0 and bmi<30.9:
    print("you are obese")
else:
    print("you are extreme obese")