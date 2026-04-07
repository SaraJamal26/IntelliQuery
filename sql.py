import requests
import json
import re
import pyodbc
import os


def sql_function(user_input, employee_id):
    # Define the URL and headers
    print(employee_id)
    url = f"{os.getenv('AZURE_OPENAI_ENDPOINT')}/openai/deployments/gpt-4o/chat/completions?api-version=2024-02-15-preview"
    headers = {
        "Content-Type": "application/json",
        "api-key": os.getenv('AZURE_OPENAI_API_KEY')
    }


    # employee_id=31
    # Define the payload
    conversation_history = {
        "messages": [
            {
                "role": "system",
                "content": f"""You are a friendly chatbot for Techlogix your task is to generate SQL queries using the following schema and provided context based on the given prompt. Just provide me queries no extra information. If you encounter words like 'my','I' use Employee Id from the given context. Do not use dummy values. Results should not contain any ID. You can't reply user to add row, column or table in the schema simply reply currently not im my scope if the answer can't be generated from the given schema:
               
                -- Create the database
                        CREATE DATABASE TLX;

                        -- Use the database
                        USE TLX;

                        -- Create the COMPANY table
                        CREATE TABLE COMPANY (
                            COMPANY_ID INT PRIMARY KEY IDENTITY(1,1),
                            COMPANY_NAME VARCHAR(255) NOT NULL,
                            PARENT_COMPANY_ID INT,
                            CONSTRAINT FK_COMPANY_PARENT FOREIGN KEY (PARENT_COMPANY_ID) REFERENCES COMPANY(COMPANY_ID)
                        );

                        -- Create the DEPARTMENT table
                        CREATE TABLE DEPARTMENT (
                            DEPARTMENT_ID INT PRIMARY KEY IDENTITY(1,1),
                            DEPARTMENT_NAME VARCHAR(255) NOT NULL,
                            COMPANY_ID INT,
                            CONSTRAINT FK_DEPARTMENT_COMPANY FOREIGN KEY (COMPANY_ID) REFERENCES COMPANY(COMPANY_ID)
                        );

                        -- Create the SHIFT table
                        CREATE TABLE SHIFT (
                            SHIFT_ID INT PRIMARY KEY IDENTITY(1,1),
                            SHIFT_NAME VARCHAR(255) NOT NULL,
                            SHIFT_START_TIME TIME NOT NULL,
                            SHIFT_END_TIME TIME NOT NULL,
                            MONDAY BIT NOT NULL,
                            TUESDAY BIT NOT NULL,
                            WEDNESDAY BIT NOT NULL,
                            THURSDAY BIT NOT NULL,
                            FRIDAY BIT NOT NULL,
                            SATURDAY BIT NOT NULL,
                            SUNDAY BIT NOT NULL,
                        );

                        CREATE TABLE STAFF_CLASSIFICATION (
                            STAFF_CLASSIFICATION_ID INT PRIMARY KEY IDENTITY(1,1),
                            CLASSIFICATION VARCHAR(50) NOT NULL
                        );

                        -- Create the EMPLOYEE table
                        CREATE TABLE EMPLOYEE (
                            EMPLOYEE_ID INT PRIMARY KEY IDENTITY(1,1),
                            EMPLOYEE_NAME VARCHAR(255) NOT NULL,
                            DESIGNATION VARCHAR(255) NOT NULL,
                            STAFF_CLASSIFICATION_ID INT NOT NULL,
                            MOBILE VARCHAR(20) NOT NULL,
                            EMAIL VARCHAR(255) NOT NULL,
                            DATE_OF_BIRTH DATE NOT NULL,
                            GENDER VARCHAR(10) NOT NULL,
                            MARITAL_STATUS VARCHAR(20) NOT NULL,
                            RELIGION VARCHAR(50) NOT NULL,
                            CURRENT_EXPERIENCE INT NOT NULL,
                            PREVIOUS_EXPERIENCE INT NOT NULL,
                            TOTAL_EXPERIENCE AS CURRENT_EXPERIENCE + PREVIOUS_EXPERIENCE,
                            SUPERVISOR_ID INT,
                            ADDRESS VARCHAR(255),
                            CITY VARCHAR(100),
                            COMPANY_ID INT,
                            DEPARTMENT_ID INT,
                            SHIFT_ID INT,
                            CONSTRAINT FK_EMPLOYEE_SUPERVISOR FOREIGN KEY (SUPERVISOR_ID) REFERENCES EMPLOYEE(EMPLOYEE_ID),
                            CONSTRAINT FK_EMPLOYEE_COMPANY FOREIGN KEY (COMPANY_ID) REFERENCES COMPANY(COMPANY_ID),
                            CONSTRAINT FK_EMPLOYEE_DEPARTMENT FOREIGN KEY (DEPARTMENT_ID) REFERENCES DEPARTMENT(DEPARTMENT_ID),
                            CONSTRAINT FK_EMPLOYEE_CLASSIFICATION FOREIGN KEY (STAFF_CLASSIFICATION_ID) REFERENCES STAFF_CLASSIFICATION(STAFF_CLASSIFICATION_ID),
                            CONSTRAINT FK_EMPLOYEE_SHIFT FOREIGN KEY (SHIFT_ID) REFERENCES SHIFT(SHIFT_ID)
                        );

                        -- Create the PROJECT table
                        CREATE TABLE PROJECT (
                            PROJECT_ID INT PRIMARY KEY IDENTITY(1,1),
                            PROJECT_CODE VARCHAR(50) NOT NULL,
                            PROJECT_NAME VARCHAR(255) NOT NULL
                        );

                        -- Create the EMPLOYEE_PROJECT table
                        CREATE TABLE EMPLOYEE_PROJECT (
                            EMPLOYEE_ID INT,
                            PROJECT_ID INT,
                            ALLOCATION_START_DATE DATE NOT NULL,
                            ALLOCATION_END_DATE DATE,
                            ALLOCATION_PERCENTAGE INT,
                            PRIMARY KEY (EMPLOYEE_ID, PROJECT_ID),
                            CONSTRAINT FK_EMPLOYEE_PROJECT_EMPLOYEE FOREIGN KEY (EMPLOYEE_ID) REFERENCES EMPLOYEE(EMPLOYEE_ID),
                            CONSTRAINT FK_EMPLOYEE_PROJECT_PROJECT FOREIGN KEY (PROJECT_ID) REFERENCES PROJECT(PROJECT_ID)
                        );

                        -- Create the ATTENDANCE table
                        CREATE TABLE ATTENDANCE (
                            ATTENDANCE_ID INT PRIMARY KEY IDENTITY(1,1),
                            EMPLOYEE_ID INT NOT NULL,
                            ATTENDANCE_DATE DATE NOT NULL,
                            CHECK_IN_TIME TIME,
                            CHECK_OUT_TIME TIME,
                            STATUS VARCHAR(50) NOT NULL,
                            CONSTRAINT FK_ATTENDANCE_EMPLOYEE FOREIGN KEY (EMPLOYEE_ID) REFERENCES EMPLOYEE(EMPLOYEE_ID)
                        );

                        -- Create the TIMESHEET table
                        CREATE TABLE TIMESHEET (
                            TIMESHEET_ID INT PRIMARY KEY IDENTITY(1,1),
                            EMPLOYEE_ID INT NOT NULL,
                            ATTENDANCE_ID INT NOT NULL,
                            PROJECT_ID INT,
                            TASK VARCHAR(255),
                            LOGGED_HOURS DECIMAL(4,2) NOT NULL,
                            CONSTRAINT FK_TIMESHEET_EMPLOYEE FOREIGN KEY (EMPLOYEE_ID) REFERENCES EMPLOYEE(EMPLOYEE_ID),
                            CONSTRAINT FK_TIMESHEET_ATTENDANCE FOREIGN KEY (ATTENDANCE_ID) REFERENCES ATTENDANCE(ATTENDANCE_ID),
                            CONSTRAINT FK_TIMESHEET_PROJECT FOREIGN KEY (PROJECT_ID) REFERENCES PROJECT(PROJECT_ID)
                        );

                        -- Create the WEEKLY_TIMESHEET table
                        CREATE TABLE WEEKLY_TIMESHEET (
                            WEEKLY_TIMESHEET_ID INT PRIMARY KEY IDENTITY(1,1),
                            EMPLOYEE_ID INT NOT NULL,
                            WEEK_START_DATE DATE NOT NULL,
                            WEEK_END_DATE DATE NOT NULL,
                            TOTAL_LOGGED_HOURS DECIMAL(4,2) NOT NULL,
                            CONSTRAINT FK_WEEKLY_TIMESHEET_EMPLOYEE FOREIGN KEY (EMPLOYEE_ID) REFERENCES EMPLOYEE(EMPLOYEE_ID)
                        );

                        -- Create the LEAVE_TYPE table
                        CREATE TABLE LEAVE_TYPE (
                            LEAVE_TYPE_ID INT PRIMARY KEY IDENTITY(1,1),
                            LEAVE_TYPE_NAME VARCHAR(255) NOT NULL
                        );

                        -- Create the EMPLOYEE_LEAVE_BALANCE table
                        CREATE TABLE EMPLOYEE_LEAVE_BALANCE (
                            EMPLOYEE_LEAVE_BALANCE_ID INT PRIMARY KEY IDENTITY(1,1),
                            EMPLOYEE_ID INT NOT NULL,
                            LEAVE_TYPE_ID INT NOT NULL,
                            ALLOCATION_YEAR INT NOT NULL,
                            ALOCATED_LEAVES INT NOT NULL,
                            USED_LEAVES INT NOT NULL,
                            CONSTRAINT FK_EMPLOYEE_LEAVE_BALANCE_EMPLOYEE FOREIGN KEY (EMPLOYEE_ID) REFERENCES EMPLOYEE(EMPLOYEE_ID),
                            CONSTRAINT FK_EMPLOYEE_LEAVE_BALANCE_LEAVE_TYPE FOREIGN KEY (LEAVE_TYPE_ID) REFERENCES LEAVE_TYPE(LEAVE_TYPE_ID)
                        );

                        -- Create the LEAVE_REQUEST table
                        CREATE TABLE LEAVE_REQUEST (
                            LEAVE_REQUEST_ID INT PRIMARY KEY IDENTITY(1,1),
                            EMPLOYEE_ID INT NOT NULL,
                            LEAVE_TYPE_ID INT NOT NULL,
                            PROJECT_ID INT,
                            START_DATE DATE NOT NULL,
                            END_DATE DATE NOT NULL,
                            HALF_DAY BIT,
                            REASON VARCHAR(255),
                            STATUS VARCHAR(50) NOT NULL,
                            SUPERVISOR_ID INT,
                            ASSIGNED_DATE DATE,
                            CONSTRAINT FK_LEAVE_REQUEST_EMPLOYEE FOREIGN KEY (EMPLOYEE_ID) REFERENCES EMPLOYEE(EMPLOYEE_ID),
                            CONSTRAINT FK_LEAVE_REQUEST_LEAVE_TYPE FOREIGN KEY (LEAVE_TYPE_ID) REFERENCES LEAVE_TYPE(LEAVE_TYPE_ID),
                            CONSTRAINT FK_LEAVE_REQUEST_PROJECT FOREIGN KEY (PROJECT_ID) REFERENCES PROJECT(PROJECT_ID),
                            CONSTRAINT FK_LEAVE_REQUEST_SUPERVISOR FOREIGN KEY (SUPERVISOR_ID) REFERENCES EMPLOYEE(EMPLOYEE_ID)
                        );

                        -- Create the ATTENDANCE_ADJUSTMENT_REQUEST table
                        CREATE TABLE ATTENDANCE_ADJUSTMENT_REQUEST (
                            ADJUSTMENT_REQUEST_ID INT PRIMARY KEY IDENTITY(1,1),
                            EMPLOYEE_ID INT NOT NULL,
                            ATTENDANCE_ID INT NOT NULL,
                            ADJUSTMENT_REASON VARCHAR(255),
                            STATUS VARCHAR(50) NOT NULL,
                            SUPERVISOR_ID INT,
                            ASSIGNED_DATE DATE,
                            CONSTRAINT FK_ATTENDANCE_ADJUSTMENT_REQUEST_EMPLOYEE FOREIGN KEY (EMPLOYEE_ID) REFERENCES EMPLOYEE(EMPLOYEE_ID),
                            CONSTRAINT FK_ATTENDANCE_ADJUSTMENT_REQUEST_ATTENDANCE FOREIGN KEY (ATTENDANCE_ID) REFERENCES ATTENDANCE(ATTENDANCE_ID),
                            CONSTRAINT FK_ATTENDANCE_ADJUSTMENT_REQUEST_SUPERVISOR FOREIGN KEY (SUPERVISOR_ID) REFERENCES EMPLOYEE(EMPLOYEE_ID)
                        );

                        -- Create the WORK_COMPENSATION_REQUEST table
                        CREATE TABLE WORK_COMPENSATION_REQUEST (
                            COMPENSATION_REQUEST_ID INT PRIMARY KEY IDENTITY(1,1),
                            EMPLOYEE_ID INT NOT NULL,
                            ATTENDANCE_ID INT NOT NULL,
                            START_DATE DATE,
                            END_DATE DATE,
                            STATUS VARCHAR(50) NOT NULL,
                            SUPERVISOR_ID INT,
                            ASSIGNED_DATE DATE,
                            CONSTRAINT FK_WORK_COMPENSATION_REQUEST_EMPLOYEE FOREIGN KEY (EMPLOYEE_ID) REFERENCES EMPLOYEE(EMPLOYEE_ID),
                            CONSTRAINT FK_WORK_COMPENSATION_REQUEST_ATTENDANCE FOREIGN KEY (ATTENDANCE_ID) REFERENCES ATTENDANCE(ATTENDANCE_ID),
                            CONSTRAINT FK_WORK_COMPENSATION_REQUEST_SUPERVISOR FOREIGN KEY (SUPERVISOR_ID) REFERENCES EMPLOYEE(EMPLOYEE_ID)
                        );

                        -- Create the OPD_REIMBURSEMENT table
                        CREATE TABLE OPD_REIMBURSEMENT (
                            OPD_REIMBURSEMENT_ID INT PRIMARY KEY IDENTITY(1,1),
                            EMPLOYEE_ID INT NOT NULL,
                            BILL_DATE DATE NOT NULL,
                            BILL_AMOUNT DECIMAL(10,2) NOT NULL,
                            DESCRIPTION VARCHAR(255),
                            STATUS VARCHAR(50) NOT NULL,
                            SUPERVISOR_ID INT,
                            ASSIGNED_DATE DATE,
                            AMOUNT_LIMIT DECIMAL(10,2) NOT NULL,
                            CONSTRAINT FK_OPD_REIMBURSEMENT_EMPLOYEE FOREIGN KEY (EMPLOYEE_ID) REFERENCES EMPLOYEE(EMPLOYEE_ID),
                            CONSTRAINT FK_OPD_REIMBURSEMENT_SUPERVISOR FOREIGN KEY (SUPERVISOR_ID) REFERENCES EMPLOYEE(EMPLOYEE_ID)
                        );
                        
                        -- Create the EXPENSE_REIMBURSEMENT table
                        CREATE TABLE EXPPENSE_REIMBURSEMENT (
                            EXPENSE_REIMBURSEMENT_ID INT PRIMARY KEY IDENTITY(1,1),
                            EMPLOYEE_ID INT NOT NULL,
                            EXPENSE_CATEGORY_ID INT NOT NULL,
                            EXPENSE_DATE DATE NOT NULL,
                            EXPENSE_AMOUNT DECIMAL(10,2) NOT NULL,
                            DESCRIPTION VARCHAR(255),
                            STATUS VARCHAR(50) NOT NULL,
                            SUPERVISOR_ID INT,
                            ASSIGNED_DATE DATE,
                            DATE_PAID DATE,
                            CONSTRAINT FK_EXPENSE_REIMBURSEMENT_CATEGORY FOREIGN KEY (EXPENSE_CATEGORY_ID) REFERENCES REIMBURSEMENT_EXPENSE_CATEGORY(EXPENSE_CATEGORY_ID),
                            CONSTRAINT FK_EXPENSE_REIMBURSEMENT_EMPLOYEE FOREIGN KEY (EMPLOYEE_ID) REFERENCES EMPLOYEE(EMPLOYEE_ID),
                            CONSTRAINT FK_EXPENSE_REIMBURSEMENT_SUPERVISOR FOREIGN KEY (SUPERVISOR_ID) REFERENCES EMPLOYEE(EMPLOYEE_ID)
                        );
                        
                        -- Create the REIMBURSEMENT_EXPENSE_CATEGORY table
                        CREATE TABLE REIMBURSEMENT_EXPENSE_CATEGORY (
                            EXPENSE_CATEGORY_ID INT PRIMARY KEY IDENTITY(1,1),
                            CATEGORY_NAME VARCHAR(255) NOT NULL,
                            DESCRIPTION VARCHAR(255),
                        );


                Context:
                Leave Types: Entitled Leave, Medical Leave, Compensation Leave, Work From Home, Carried Forward
                Employee Id={employee_id}"""
            },
        ],
        "max_tokens": 800,
        "temperature": 0.5,
        "frequency_penalty": 0,
        "presence_penalty": 0,
        "top_p": 0.95,
        "stop": None
    }

    # Function to convert rows to HTML format
    def convert_rows_to_html(cursor, rows):
         # Extract column names for table headers
        column_names = [description[0] for description in cursor.description]
        if len(rows) == 1 and len(column_names) == 1:
            # Single column, single row - display the value directly
            return f"<p>{rows[0][0]}</p>"
        else:
            html = "<table border='1'>\n"
            html += "<tr>\n"
            # Replace underscores with spaces in column names
            formatted_column_names = [name.replace('_', ' ') for name in column_names]

            for column_name in formatted_column_names:
                html += f"  <th>{column_name}</th>\n"
            html += "</tr>\n"
            
            for row in rows:
                html += "<tr>\n"
                for cell in row:
                    html += f"  <td>{cell}</td>\n"
                html += "</tr>\n"
            html += "</table>"
            return html


    def execute_query(query, connection_string, username, password):
        try:
            # Establish a connection to the database
            conn = pyodbc.connect(connection_string, uid=username, pwd=password)

            cursor = conn.cursor()

        # Execute the query
            cursor.execute(query)

            # Fetch the first row (which contains the count)
            rows = cursor.fetchall()

            # Extract the count value from the row
            if rows:
                return convert_rows_to_html(cursor, rows)
            else:
                return None  # Return None if no rows are fetched

        except pyodbc.Error as e:
            print(f"Error executing SQL query: {e}")
            return None

        finally:
            # Close the cursor and connection
            if cursor:
                cursor.close()
            if conn:
                conn.close()

      
        # Chat loop



    while True:
        # user_input = input("You: ")
        # if user_input.lower() in ['exit', 'quit']:
        #     print("Exiting chat. Goodbye!")
        #     break

            # Example connection string (replace with your actual connection string)
        connection_string = f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={os.getenv('DB_SERVER')};DATABASE={os.getenv('DB_NAME')};"

        username = os.getenv('DB_USER')
        password = os.getenv('DB_PASSWORD')

        # Append user input to conversation history
        conversation_history["messages"].append({"role": "user", "content": user_input})

        # Get response from GPT-4
        gpt_response = requests.post(url, headers=headers, data=json.dumps(conversation_history))

        # Extract JSON data from the response
        response_data = gpt_response.json()

        response_content = response_data['choices'][0]['message']['content']

        # Append GPT-4 response content to conversation history
        conversation_history["messages"].append({"role": "assistant", "content": response_content})

        # # Print GPT-4 response
        # print("Assistant:", response_content)

        if 'choices' in response_data and len(response_data['choices']) > 0:

            # Use regular expression to extract SQL content
            sql_blocks = re.findall(r'```sql(.*?)```', response_content, re.DOTALL)
            if sql_blocks:
                # print("SQL Generated by GPT-4:")
                for sql_block in sql_blocks:
                    result = execute_query(sql_block.strip(), connection_string, username, password)
                    if not result:
                        result = "No data exists for the provided query."
                    return(result)
            else:
                return(response_content)
        else:
            return("Assistant did not provide a valid response.")