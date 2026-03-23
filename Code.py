import tkinter as tk
import csv


# Task A: Input Validation
def validate_date_input():
    while True:
        get_date = input('Please enter the day of the survey in the format dd: ')
        try:
            date = int(get_date)
            if 1 <= date <= 31:
                break
            else:
               print('Out of range - values must be in the range 1 and 31.')  
        except ValueError :
            print('Integer required')
       

    while True:   
        get_month = input('Please enter the month of the survey in the format MM: ')
        try:
            month = int(get_month)
            if 1 <= month <= 12:
                break
            else:
               print('Out of range - values must be in the range 1 and 12.')  
        except ValueError :
            print('Integer required')

    while True:   
        get_year = input('Please enter the month of the survey in the format YYYY: ')
        try:
            year = int(get_year)
            if 2000 <= year <= 2024:
                break
            else:
               print('Out of range - values must be in the range 2000 and 2024.')  
        except ValueError :
            print('Integer required')

    if year % 4 != 0 and month == 2 and date == 29 :        #ensuring whether its a leap year or not
            print('invalid date in a leap year')
            processor = MultiCSVProcessor()
            processor.handle_user_interaction()


    define_file_path(date,month,year)   #calling function to access file path
    
     

# Validation logic goes here

def define_file_path(date,month,year):    #defining the function with the enterd DD/MM/YYYY
    try:
        global file_name, date_str  
        file_name = f'traffic_data{date:02d}{month:02d}{year:02d}.csv'  # to have the directory of the file
        date_str = f'{date:02d}/{month:02d}/{year:02d}'

        process_csv_data()      #if the file path is correct calling the specific function to do all the calculations

    except FileNotFoundError:
        print('File not Found')
        processor = MultiCSVProcessor()
        processor.handle_user_interaction()   # if the required file doesn't exist calling the function again to ask whether user need another file to select



    
# Task B: Processed Outcomes

def process_csv_data():

    global hour, date_str, hourly_traffic_data, tot_vehicles, tot_trucks, tot_hybrids, two_wheeled, elm_ave_north, straight, tot_bikes, speed_exceeding_vehicles, elm_ave, hanley_road, scooters_in_elm, truck_perc, avg_bikes_per_hr, perc_scooters_in_elm, total_vehicles_in_peak_hanley, per_hour_vehicles
    
    with open(file_name , mode='r') as file:
        content=csv.reader(file)
        next(content)     # to skip the header

        rainy_hours = []        # to append the hours of rain
        hourly_count_hanley = [0]*24   # to have 24 elements in the list and edit it as the no.of vehicles passed in that hour
        hourly_traffic_data = {hour: [0, 0] for hour in range(24)}  # To aggregate traffic for Task D
        
        tot_vehicles = 0
        tot_trucks = 0
        tot_hybrids = 0
        two_wheeled = 0
        elm_ave_north = 0
        straight = 0
        tot_bikes = 0
        speed_exceeding_vehicles = 0
        elm_ave = 0
        hanley_road = 0
        scooters_in_elm =0
        per_hour_vehicles= 0
        total_vehicles_in_peak_hanley = 0
        
        for row in content:  
            tot_vehicles += 1           # total number of vehicles
            vehicle_type = row[8].strip().lower()
            junction = row[0].strip().lower()
            direct_in = row[3].strip().lower() 
            direct_out = row[4].strip().lower() 
            junc_speeding = int(row[6].strip()) if row[6].strip().isdigit() else 0      #to ensure row[6] only consist integers
            vehicle_speed = int(row[7].strip()) if row[6].strip().isdigit() else 0      #to ensure row[7] only consist integers     
            electric_hybrid = row[9].strip().lower()

            time = row[2].strip() 
            hour = int(time.split(':')[0])      #exracting hours from HH:MM:SS format

            weather = row[5].strip().lower()

            if vehicle_type == 'truck':     #total number of trucks recorded 
                tot_trucks += 1
            if electric_hybrid == 'true':       #total number of electric vehicles recorded
                tot_hybrids += 1
            if vehicle_type in ['bicycle','motorcycle','scooter']:      #total number of two-wheeled vehicles recorded
                two_wheeled += 1     
            if junction in ['elm avenue/rabbit road'] and  direct_out in ['n'] and vehicle_type in ['buss']:        #total number of Busses leaving Elm Avenue/Rabbit Road heading North 
                elm_ave_north += 1
            if direct_in == direct_out :        #total number of Vehicles through both junctions not turning left or right 
                straight += 1
            if vehicle_type == 'bicycle' :      #to find the average no. of bikes per hour
                tot_bikes += 1
            if junc_speeding < vehicle_speed :  #number of Vehicles recorded as over the speed limit
                speed_exceeding_vehicles += 1
            if junction in ['elm avenue/rabbit road']:  # total no.of vehicles through this junction
                elm_ave += 1
                hourly_traffic_data[hour][0] += 1  # Update Elm Avenue count for Task D
            else:
                hanley_road += 1
                hourly_count_hanley[hour] += 1     # to get count of no.of vehicles recorded in hanley highway per hour
                hourly_traffic_data[hour][1] += 1  # Update Hanley Highway count for Task D
            if vehicle_type == 'scooter' and junction == 'elm avenue/rabbit road':
                scooters_in_elm += 1 

            if weather == 'heavy rain' or weather == 'light rain' :
                if hour not in rainy_hours:    # Check if the hour is already in the list
                    rainy_hours.append(hour)        # if not append the hour

        truck_perc = round((tot_trucks/(tot_vehicles-1))*100)       #percentage of total vehicles that are trucks
        avg_bikes_per_hr = round(tot_bikes/hour)        # average number of Bikes per hour 
        perc_scooters_in_elm = round((scooters_in_elm/elm_ave)*100)
        hours_of_rain = len(rainy_hours)    # gets the count of hours which has rain
        max_count = max(hourly_count_hanley)       # gets the maximum count of vehicles 
        max_hour = hourly_count_hanley.index(max_count)    #gets the index from the list which has maximum count and that index is the HH(hour) in HH:MM:SS format

        #assigning the values that should be displayed according to a order in a list
        outcomes = [file_name, tot_vehicles, tot_trucks, tot_hybrids, two_wheeled, elm_ave_north, straight, truck_perc, avg_bikes_per_hr, speed_exceeding_vehicles, elm_ave, hanley_road, perc_scooters_in_elm,max_count,max_hour,hours_of_rain]

        histogram_app = HistogramApp(hourly_traffic_data, date_str)
        histogram_app.run()

        display_outcomes(outcomes)
        

# Task C: Save Results to Text File
def save_results_to_file(outcomes, file_name="results.txt"):
    """
    Saves the processed outcomes to a text file and appends if the program loops.
    """
    with open(file_name , 'a') as file:
        file.write(f'''
            *************************** 
            data file selected is {outcomes[0]}
            ***************************

            The total number of vehicles recorded for this date is {outcomes[1]}
            The total number of trucks recorded for this date is {outcomes[2]}
            The total number of electric vehicles for this date is {outcomes[3]}
            The total number of two-wheeled vehicles for this date is {outcomes[4]}
            The total number of Busses leaving Elm Avenue/Rabbit Road heading North is {outcomes[5]}
            The total number of Vehicles through both junctions not turning left or right is {outcomes[6]}
            The percentage of total vehicles recorded that are trucks for this date is {outcomes[7]}%
            The average number of Bikes per hour for this date is {outcomes[8]}
            
            The total number of Vehicles recorded as over the speed limit for this date is {outcomes[9]}
            The total number of vehicles recorded through Elm Avenue/Rabbit Road junction is {outcomes[10]}
            The total number of vehicles recorded through Hanley Highway/Westway junction is {outcomes[11]} 
            {outcomes[12]}% of vehicles recorded through Elm Avenue/Rabbit Road are scooters. 
            
            The highest number of vehicles in an hour on Hanley Highway/Westway is {outcomes[13]}
            The most vehicles through Hanley Highway/Westway were recorded between {outcomes[14]}:00 and {outcomes[14]+1}:00
            The number of hours of rain for this date is {outcomes[15]}
       ''')               

def display_outcomes(outcomes):
    
    """
    Displays the calculated outcomes in a clear and formatted way.
    """
    print(f'''
            *************************** 
            data file selected is {outcomes[0]}
            ***************************

            The total number of vehicles recorded for this date is {outcomes[1]}
            The total number of trucks recorded for this date is {outcomes[2]}
            The total number of electric vehicles for this date is {outcomes[3]}
            The total number of two-wheeled vehicles for this date is {outcomes[4]}
            The total number of Busses leaving Elm Avenue/Rabbit Road heading North is {outcomes[5]}
            The total number of Vehicles through both junctions not turning left or right is {outcomes[6]}
            The percentage of total vehicles recorded that are trucks for this date is {outcomes[7]}%
            The average number of Bikes per hour for this date is {outcomes[8]}
            
            The total number of Vehicles recorded as over the speed limit for this date is {outcomes[9]}
            The total number of vehicles recorded through Elm Avenue/Rabbit Road junction is {outcomes[10]}
            The total number of vehicles recorded through Hanley Highway/Westway junction is {outcomes[11]} 
            {outcomes[12]}% of vehicles recorded through Elm Avenue/Rabbit Road are scooters. 
            
            The highest number of vehicles in an hour on Hanley Highway/Westway is {outcomes[13]}
            The most vehicles through Hanley Highway/Westway were recorded between {outcomes[14]}:00 and {outcomes[14]+1}:00
            The number of hours of rain for this date is {outcomes[15]}
        ''')

    save_results_to_file(outcomes, file_name='results.txt')         #calling the funcyion to save results

    processor = MultiCSVProcessor()
    processor.handle_user_interaction()       #asking whether user need another data file to a different date


# Task E: Handling Multiple CSV Files
class MultiCSVProcessor:
    def __init__(self):
        self.current_data = None

    def load_csv_file(self, file_path):
        try:
            with open(file_path, mode='r') as file:
                content = csv.reader(file)
                next(content)
                self.current_data = list(content)
        except FileNotFoundError:
            print("File not found. Please ensure the correct file path.")

    def clear_previous_data(self):
        self.current_data = None

    def process_data(self):
        if not self.current_data:
            print("No data loaded.")
            return

        # Placeholder for processing logic
        print("Processing data...")

    def handle_user_interaction(self):
        while True:
            continue_choice = input("Do you want to load another dataset? (Y/N): ").strip().lower()
            if continue_choice == 'y':
                validate_date_input()
                break
            elif continue_choice == 'n':
                print("Exiting program.")
                exit()
            else:
                print("Invalid input. Please enter 'Y' or 'N'.")

# Task D: Histogram Display
class HistogramApp:
    def __init__(self, hourly_traffic_data, date_str):
        """
        Initializes the histogram application with the traffic data and selected date.
        """
        self.traffic_data = hourly_traffic_data
        self.date = date_str
        self.root = tk.Tk()
        self.canvas = tk.Canvas(self.root, width=10000, height=650, bg='#C0D1C7')
        self.canvas.pack()

    def setup_window(self):
        self.root.title(f"Traffic Histogram - {self.date}")

    def draw_histogram(self):
        max_vehicles = max(sum(counts) for counts in self.traffic_data.values())
        bar_width = 20
        spacing = 50

        for i, (hour, counts) in enumerate(self.traffic_data.items()):
            elm_count, hanley_count = counts

            elm_height = (elm_count / max_vehicles) * 400
            hanley_height = (hanley_count / max_vehicles) * 400

            # Elm Avenue bar
            self.canvas.create_rectangle(
                spacing + i * (bar_width * 2 + 20), 500 - elm_height,
                spacing + i * (bar_width * 2 + 20) + bar_width, 500,
                fill='#44916F')
            
            self.canvas.create_text(spacing + i * (bar_width * 2 + 20) + bar_width // 2, (500 - elm_height) - 10, 
                                    text=str(elm_count), font=("Helvetica", 8), fill="#0B6E4F")


            # Hanley Highway bar
            self.canvas.create_rectangle(
                spacing + i * (bar_width * 2 + 20) + bar_width , 500 - hanley_height,
                spacing + i * (bar_width * 2 + 20) + 2 * bar_width , 500,
                fill='#B2D9C4')
            
            self.canvas.create_text(spacing + i * (bar_width * 2 + 20) + bar_width+bar_width  // 2, (500 - hanley_height) - 10, 
                                    text=str(hanley_count), font=("Helvetica", 8), fill="#44916F")

        for i, hour in enumerate(self.traffic_data.keys()):
            # Calculate the midpoint between Elm Avenue and Hanley Highway bars
            midpoint = spacing + i * (bar_width * 2 + 20) + bar_width
            # Add hour label below the x-axis
            self.canvas.create_text(
                midpoint,
                520,  # Position slightly below the x-axis
                text=f"{hour:02d}",
                font=("Helvetica", 10),
                fill="black"
            )

        # Draw axes
        self.canvas.create_line(50, 500, 1460, 500 )

        self.canvas.create_text(380, 50, text=f'Histogram of Vehicle Frequency Per Hour ({date_str})', font=('Arial', 20))
        self.canvas.create_text(800, 600, text=f"Hours 00:00 to 24:00", font=("Arial", 15))


    def add_legend(self):
        self.canvas.create_rectangle(80, 100, 50, 130, fill='#44916F')
        self.canvas.create_text(100, 115, text="Elm Avenue", anchor='w')

        self.canvas.create_rectangle(80, 150, 50, 180, fill='#B2D9C4')
        self.canvas.create_text(100, 165, text="Hanley Highway", anchor='w')

    def run(self):
        self.setup_window()
        self.draw_histogram()
        self.add_legend()
        self.root.mainloop()


validate_date_input()   #calling the program







