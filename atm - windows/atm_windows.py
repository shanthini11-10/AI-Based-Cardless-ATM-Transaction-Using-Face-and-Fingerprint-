#pip3 install pillow
#pip3 install numpy
#pip3 install opencv-python
#pip3 install imutils
#pip3 install scipy
#pip3 install face-recognition


from tkinter import *
from tkinter import messagebox
from PIL import Image, ImageTk
import sqlite3
import time

import smtplib
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
import os
import math, random

import numpy as np
import imutils
import cv2
import face_recognition
import PIL.Image, PIL.ImageTk

from scipy.spatial import distance as dist
from imutils import face_utils
import dlib

Courier = ('Courier',17,'bold')

       
class Atm:
    txOTP = 0
    rxOTP = 0
    
    bypass = False
    
    account_number1 = 12345
    account_number2 = 67890
    account_number3 = 78901

    finger_id1 = 0
    finger_id2 = 1
    finger_id3 = 2
    
    def __init__(self,main):
        self.last_frame = None
        self.conn = sqlite3.connect('atm.db',timeout=100)
        self.login = False
        self.main = main
        self.top = Label(self.main,text='DI-BANK',bg='#1069a5',fg='white',font=('Courier',30,'bold'))
        self.top.pack(fill=X)
        #self.frame = Frame(self.main,bg='#2193b0',width=600,height=500)
        self.frame = Frame(self.main,bg='#2193b0',width=main.winfo_screenwidth(),height=main.winfo_screenheight())

        self.account = Label(self.frame,text='Account Number',bg="#728B8E",fg="white",font=Courier)
        self.accountEntry = Entry(self.frame,bg='#FFFFFF',highlightcolor="#50A8B0", highlightthickness=2, highlightbackground="white")
        self.pin = Label(self.frame,text='Pin',bg="#728B8E",fg="white",font=Courier)
        self.pinEntry = Entry(self.frame,show='*',bg='#FFFFFF',highlightcolor="#50A8B0", highlightthickness=2, highlightbackground="white")
        self.button = Button(self.frame,text='Login',bg='#1f1c2c',fg='white',font=('Courier',20,'bold'),command=self.validate)
        self.quit = Button(self.frame,text='Quit',bg='#1f1c2c',fg='white',font=('Courier',20,'bold'),command=self.main.destroy)

        self.account.place(x=main.winfo_screenwidth()/4+45,y=100,width=220,height=20)
        self.accountEntry.place(x=main.winfo_screenwidth()/4+325,y=97,width=200,height=25)
        self.pin.place(x=main.winfo_screenwidth()/4+45,y=180,width=220,height=20)
        self.pinEntry.place(x=main.winfo_screenwidth()/4+325,y=180,width=200,height=25)
        self.button.place(x=main.winfo_screenwidth()/4+240,y=260,width=100,height=30)
        self.quit.place(x=main.winfo_screenwidth()/4+240,y=420,width=100,height=30)
        self.frame.pack()

    def withdraw_pop_up(self):
        top = self.top = Toplevel()
        Label(top, text="Value").pack()
        self.e = Entry(top)
        self.e.pack(padx=5)
        b = Button(top, text="OK", command=self.withdraw_ok)
        b.pack(pady=5)
        return self.e.get()
    
    def withdraw2(self):
        
        self.remove_change_pin()
        self.label = Label(self.frame, text='Enter amount to Withdraw', font=('Courier', 10, 'bold'))
        self.label.place(x=main.winfo_screenwidth()/4+180, y=180, width=300, height=100)
        self.amount = Entry(self.frame, bg='#FFFFFF', highlightcolor="#50A8B0", highlightthickness=2,
                            highlightbackground="white")
        self.submitButton = Button(self.frame, text='Submit', bg='#1f1c2c', fg='white', font=('Courier', 10, 'bold'))

        self.amount.place(x=main.winfo_screenwidth()/4+195, y=300, width=160, height=20)
        self.submitButton.place(x=main.winfo_screenwidth()/4+365, y=300, width=100, height=20)
        self.submitButton.bind("<ButtonRelease-1>", self.with_trans)
        
        self.top.destroy()
        
    def withdraw_ok(self):
        self.rxOTP = self.e.get()
        print ("rx'd OTP", self.rxOTP)
        if self.txOTP == self.rxOTP :
            self.remove_change_pin()
            self.label = Label(self.frame, text='Enter amount to Withdraw', font=('Courier', 10, 'bold'))
            self.label.place(x=main.winfo_screenwidth()/4+180, y=180, width=300, height=100)
            self.amount = Entry(self.frame, bg='#FFFFFF', highlightcolor="#50A8B0", highlightthickness=2,
                                highlightbackground="white")
            self.submitButton = Button(self.frame, text='Submit', bg='#1f1c2c', fg='white', font=('Courier', 10, 'bold'))

            self.amount.place(x=main.winfo_screenwidth()/4+195, y=300, width=160, height=20)
            self.submitButton.place(x=main.winfo_screenwidth()/4+365, y=300, width=100, height=20)
            self.submitButton.bind("<ButtonRelease-1>", self.with_trans)
        else:
            d = 'Transaction Failure...'
            messagebox._show('Transaction Error', d)
            self.camera()
            self.sendMail("Error","Transaction Error",False)
            time.sleep(1)
        self.top.destroy()

    def deposit_pop_up(self):
        top = self.top = Toplevel()
        Label(top, text="Value").pack()
        self.e = Entry(top)
        self.e.pack(padx=5)
        b = Button(top, text="OK", command=self.deposit_ok)
        b.pack(pady=5)
        return self.e.get()
    
    def unknown_pop_up(self):
        top = self.top = Toplevel()
        Label(top, text="Value").pack()
        self.e = Entry(top)
        self.e.pack(padx=5)
        b = Button(top, text="OK", command=self.unknown_ok)
        b.pack(pady=5)
        return self.e.get()
    def deposit2(self):
        
        self.remove_change_pin()
        self.label = Label(self.frame, text='Enter amount to deposit', font=('Courier', 10, 'bold'))
        self.label.place(x=main.winfo_screenwidth()/4+180, y=180, width=300, height=100)
        self.amount = Entry(self.frame,bg='#FFFFFF',highlightcolor="#50A8B0", highlightthickness=2, highlightbackground="white")
        self.submitButton = Button(self.frame,text='Submit',bg='#1f1c2c',fg='white',font=('Courier',10,'bold'))
        self.amount.place(x=main.winfo_screenwidth()/4+195,y=300,width=160,height=20)
        self.submitButton.place(x=main.winfo_screenwidth()/4+365,y=300,width=100,height=20)
        self.submitButton.bind("<ButtonRelease-1>",self.deposit_trans)
        
        self.top.destroy()
        
    def deposit_ok(self):
        self.rxOTP = self.e.get()
        print ("rx'd OTP", self.rxOTP)
        if self.txOTP == self.rxOTP :
            self.remove_change_pin()
            self.label = Label(self.frame, text='Enter amount to deposit', font=('Courier', 10, 'bold'))
            self.label.place(x=main.winfo_screenwidth()/4+180, y=180, width=300, height=100)
            self.amount = Entry(self.frame,bg='#FFFFFF',highlightcolor="#50A8B0", highlightthickness=2, highlightbackground="white")
            self.submitButton = Button(self.frame,text='Submit',bg='#1f1c2c',fg='white',font=('Courier',10,'bold'))
            self.amount.place(x=main.winfo_screenwidth()/4+195,y=300,width=160,height=20)
            self.submitButton.place(x=main.winfo_screenwidth()/4+365,y=300,width=100,height=20)
            self.submitButton.bind("<ButtonRelease-1>",self.deposit_trans)
        else:
            d = 'Transaction Failure...'
            messagebox._show('Transaction Error', d)
            self.camera()
            self.sendMail("Error","Transaction Error",False)
            time.sleep(1)
        self.top.destroy()
        
    def unknown_ok(self):
        self.rxOTP = self.e.get()
        print ("rx'd OTP", self.rxOTP)
        if self.txOTP == self.rxOTP :
            print ("OTP MATCHED")
            self.bypass = True
            self.menu()
        else:
            d = 'Unknown Failure...'
            messagebox._show('Unknown Error', d)
            self.camera()
            self.sendMail("Bank Alert","Unknown Person",True)
            time.sleep(1)
        self.top.destroy()
        
    def fetch(self):
        self.list = []
        self.details = self.conn.execute('Select name, password, acc_no, type, balance from atm where acc_no = ?',(self.ac,))
        for i in self.details:
            self.list.append('Name = {}'.format(i[0]))
            self.list.append('Account no = {}'.format(i[2]))
            self.list.append('Type = {}'.format(i[3]))
            self.ac = i[2]
            self.list.append('Balance = Rs.{}'.format(i[4]))

    def validate(self):
        ac = False
        self.details = self.conn.execute('Select name, password, acc_no, type, balance from atm where acc_no = ?',(self.accountEntry.get(),))
        for i in self.details:
            self.ac = i[2]
            if i[2] == self.accountEntry.get():
                ac = True
            elif i[1] == self.pinEntry.get():
                ac = True
                m = '{}! Welcome to DI-BANK'.format(i[0])
                self.fetch()
                #pymsgbox.alert(m, 'Welcome!', timeout=2000)
                messagebox._show("Login Info", m)
                #self.frame.destroy()
                self.user_name = i[0]
                self.rfid(self.frame,self.ac,self.user_name)
                #self.menu()
            else:
                ac = True
                m = " Login UnsucessFull ! Wrong Password"
                messagebox._show("Login Info!", m)

            if not ac:
                m = " Wrong Acoount Number !"
                messagebox._show("Login Info!", m)

    def sendMail(self,msgText1,msgText2,pic):
        SMTP_SERVER = "smtp.mail.yahoo.com"
        SMTP_PORT = 587
        SMTP_USERNAME = "dreamerindia2021@yahoo.com"
        SMTP_PASSWORD = "ffssquwokgkoczvi"
        EMAIL_FROM = "dreamerindia2021@yahoo.com"
        EMAIL_TO = "vinothkumark03@gmail.com"
        EMAIL_SUBJECT = "ALERT MAIL FROM BANK"
        
        if pic == True:
            ImgFileName = "image.jpeg"
            img_data = open(ImgFileName, 'rb').read()
        msg = MIMEMultipart()
        
        
        msg['Subject'] = EMAIL_SUBJECT
        msg['From'] = EMAIL_FROM 
        msg['To'] = EMAIL_TO

        text1 = MIMEText("\n"+msgText1+"\n")
        msg.attach(text1)
        
        if pic == True:
            text2 = MIMEText('<img src="cid:image1">', 'html')
            msg.attach(text2)

        text3 = MIMEText("\n"+msgText2+"\n")
        msg.attach(text3)

        if pic == True:
            image = MIMEImage(img_data, name=os.path.basename(ImgFileName))
            image.add_header('Content-ID', '<image1>')
            msg.attach(image)
        
        debuglevel = False
        
        mail = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        mail.set_debuglevel(debuglevel)
        mail.starttls()
        mail.login(SMTP_USERNAME, SMTP_PASSWORD)
        mail.sendmail(EMAIL_FROM, EMAIL_TO, msg.as_string())
        mail.quit()
        print("Mail Sent")
        

    def generateOTP(self):
        digits = "0123456789"
        OTP = ""
        for i in range(4):
            OTP += digits[math.floor(random.random()*10)]
        #print (OTP)
        return OTP

    def eye_aspect_ratio(self,eye):
        A = dist.euclidean(eye[1], eye[5])
        B = dist.euclidean(eye[2], eye[4])
        C = dist.euclidean(eye[0], eye[3])
        return (A + B) / (2.0 * C)

    def camera(self):
        if self.last_frame is None:
            print("No frame available to save")
            return

        filename = "image.jpeg"
        cv2.imwrite(filename, self.last_frame)
        print("Saved detected frame:", filename)
        
    def recognize_fn(self):

        EYE_AR_THRESH = 0.25
        EYE_AR_CONSEC_FRAMES = 3
        COUNTER = 0
        BLINK_DETECTED = False

        detector = dlib.get_frontal_face_detector()
        predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")

        (lStart, lEnd) = face_utils.FACIAL_LANDMARKS_IDXS["left_eye"]
        (rStart, rEnd) = face_utils.FACIAL_LANDMARKS_IDXS["right_eye"]

        video_capture = cv2.VideoCapture(0)

        id1_image = face_recognition.load_image_file("id1.jpg")
        id1_encoding = face_recognition.face_encodings(id1_image)[0]

        id2_image = face_recognition.load_image_file("id2.jpg")
        id2_encoding = face_recognition.face_encodings(id2_image)[0]

        id3_image = face_recognition.load_image_file("id3.jpg")
        id3_encoding = face_recognition.face_encodings(id3_image)[0]

        known_encodings = [id1_encoding, id2_encoding,id3_encoding]
        known_names = ["VINOTH", "RAVI", "KUMAR"]

        name = "Unknown"

        while True:
            ret, frame = video_capture.read()
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            rects = detector(gray, 0)

            for rect in rects:
                shape = predictor(gray, rect)
                shape = face_utils.shape_to_np(shape)

                leftEye = shape[lStart:lEnd]
                rightEye = shape[rStart:rEnd]

                ear = (self.eye_aspect_ratio(leftEye) + self.eye_aspect_ratio(rightEye)) / 2.0

                if ear < EYE_AR_THRESH:
                    COUNTER += 1
                else:
                    if COUNTER >= EYE_AR_CONSEC_FRAMES:
                        BLINK_DETECTED = True
                    COUNTER = 0

                cv2.putText(frame, "Blink to Authenticate",
                            (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255), 2)

            cv2.imshow("ATM Camera", frame)

            if BLINK_DETECTED:
                self.last_frame = frame.copy()
                break

            if cv2.waitKey(1) & 0xFF == ord('q'):
                video_capture.release()
                cv2.destroyAllWindows()
                return "Unknown"

        # ---- FACE RECOGNITION AFTER BLINK ----
        ret, frame = video_capture.read()
        if not ret:
            video_capture.release()
            cv2.destroyAllWindows()
            return "Unknown"

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        locations = face_recognition.face_locations(rgb, model="hog")

        if len(locations) == 0:
            video_capture.release()
            cv2.destroyAllWindows()
            return "Unknown"

        encodings = face_recognition.face_encodings(
            rgb,
            known_face_locations=locations,
            num_jitters=1
        )
        
        for enc in encodings:
            matches = face_recognition.compare_faces(known_encodings, enc)
            face_distances = face_recognition.face_distance(known_encodings, enc)
            best = np.argmin(face_distances)
            if matches[best]:
                name = known_names[best]

        video_capture.release()
        cv2.destroyAllWindows()
        return name

                            
    def rfid(self,vali,acc_no,account_name):
       
        print ("Account No: ", acc_no)
        print ("Account Name: ", account_name)
        
        auth = True
        fail_count = 0
                
        if auth == True:
            getName = self.recognize_fn()
            print("Face recognized is ", getName)

            if getName.lower() == account_name.lower():
                print("Face MATCHED with account holder")
                self.menu()
                vali.destroy()
                return

            else:
                self.bypass = True
                self.txOTP = self.generateOTP()
                self.camera()
                self.sendMail("OTP",
                    "One time password for unknown person is " + str(self.txOTP),
                    True)
                self.unknown_pop_up()
                vali.destroy()
                return


    def menu(self):      
        self.frame = Frame(self.main,bg='#2193b0',width=main.winfo_screenwidth() ,height=main.winfo_screenheight())
        self.user_info = Button(self.frame,text='ACCOUNT INFO',bg='#1f1c2c',fg='white',font=('Courier',20,'bold'),command=self.account_details)
        self.balance_enquiry = Button(self.frame,text='BALANCE ENQ',bg='#1f1c2c',fg='white',font=('Courier',20,'bold'),command=self.check)
        self.deposit = Button(self.frame,text='DEPOSIT',bg='#1f1c2c',fg='white',font=('Courier',20,'bold'),command=self.deposit)
        self.withdraw = Button(self.frame,text='WITHDRAWAL',bg='#1f1c2c',fg='white',font=('Courier',20,'bold'),command=self.withdraw)
        self.last = Button(self.frame,text='LAST TXN',bg='#1f1c2c',fg='white',font=('Courier',15,'bold'),command=self.history)
        self.changePin = Button(self.frame,text='CHANGE PIN',bg='#1f1c2c',fg='white',font=('Courier',15,'bold'),command=self.change)
        self.quit = Button(self.frame, text='QUIT', bg='#1f1c2c', fg='white', font=('Courier', 20, 'bold'),command=self.main.destroy)

        self.user_info.place(x=main.winfo_screenwidth()/4+0,y=0,width=200,height=50)
        self.balance_enquiry.place(x=main.winfo_screenwidth()/4+0,y=450,width=200,height=50)
        self.deposit.place(x=main.winfo_screenwidth()/4+450,y=0,width=200,height=50)
        self.withdraw.place(x=main.winfo_screenwidth()/4+450,y=450,width=200,height=50)
        self.last.place(x=main.winfo_screenwidth()/4+0,y=240,width=130,height=50)
        self.changePin.place(x=main.winfo_screenwidth()/4+530, y=240, width=130, height=50)
        self.quit.place(x=main.winfo_screenwidth()/4+270,y=470,width=100,height=50)
        self.frame.pack()

    def account_details(self):
        self.entries()
        self.remove_change_pin()
        self.fetch()
        display = self.list[0]+'\n'+self.list[1]+'\n'+self.list[2]
        self.label = Label(self.frame, text=display, font=('Courier',20,'bold'))
        self.label.place(x=main.winfo_screenwidth()/4+180, y=180, width=300, height=100)

    def check(self):
        self.entries()
        self.remove_change_pin()
        self.fetch()
        b = self.list[3]
        self.label = Label(self.frame, text=b, font=('Courier',20,'bold'))
        self.label.place(x=main.winfo_screenwidth()/4+180, y=180, width=300, height=100)

    def deposit(self):
        self.deposit2()
        
    def deposit_trans(self,flag):
        if(self.amount.get()==''):
            d = 'Enter amount'
            messagebox._show('Transaction Error',d)
        else:
            self.label = Label(self.frame,text='Transaction successfull!',font=('Courier',10,'bold'))
            self.label.place(x=main.winfo_screenwidth()/4+180, y=180, width=300, height=100)
            self.conn.execute('Update atm set balance = balance+? where acc_no=?',(self.amount.get(),self.ac))
            self.conn.commit()
            self.write_deposit()
            self.entries()

    def write_deposit(self):
        
        self.last_deposit = 'An amount of Rs.{} is deposited in {}'.format(self.amount.get(), self.list[1])

        self.conn.execute('Update atm set last_txn = ? where acc_no=?',(self.last_deposit,self.ac))
        self.conn.commit()
        
        

    def withdraw(self):
        self.withdraw2()


    def with_trans(self,flag):
        if (self.amount.get() == ''):
            d = 'Enter amount'
            messagebox._show('Transaction Error', d)
        else:
            self.label = Label(self.frame, text='Transaction successfull!', font=('Courier', 10, 'bold'))
            self.label.place(x=main.winfo_screenwidth()/4+180, y=180, width=300, height=100)
            self.conn.execute('Update atm set balance = balance-? where acc_no=?', (self.amount.get(), self.ac))
            self.conn.commit()
            self.last_with()
            self.entries()


    def last_with(self):
        self.last_withdraw = 'An amount of Rs.{} is withdraw in {}'.format(self.amount.get(), self.list[1])

        self.conn.execute('Update atm set last_txn = ? where acc_no=?',(self.last_withdraw,self.ac))
        self.conn.commit()
        
 
        
    def change(self):
        self.entries()
        self.label = Label(self.frame,text='Change PIN',font=('Courier', 10, 'bold'))
        self.old = Entry(self.frame, bg='#FFFFFF', highlightcolor="#50A8B0", highlightthickness=2, highlightbackground="white")
        self.new = Entry(self.frame, bg='#FFFFFF', highlightcolor="#50A8B0", highlightthickness=2, highlightbackground="white")
        self.confirm = Entry(self.frame, bg='#FFFFFF', highlightcolor="#50A8B0", highlightthickness=2, highlightbackground="white")
        self.submit2 = Button(self.frame, text='Change', bg='#1f1c2c', fg='white', font=('Courier', 10, 'bold'))

        self.old.insert(0, 'Old password')
        self.old.bind('<FocusIn>',self.on_entry_click)
        self.new.insert(0, 'New password')
        self.new.bind('<FocusIn>', self.on_entry_click2)
        self.confirm.insert(0, 'Confirm password')
        self.confirm.bind('<FocusIn>', self.on_entry_click3)
        self.submit2.bind('<Button-1>',self.change_req)

        self.label.place(x=main.winfo_screenwidth()/4+180, y=180, width=300, height=100)
        self.old.place(x=main.winfo_screenwidth()/4+230, y=300, width=180, height=20)
        self.new.place(x=main.winfo_screenwidth()/4+230, y=330, width=180, height=20)
        self.confirm.place(x=main.winfo_screenwidth()/4+230, y=360, width=180, height=20)
        self.submit2.place(x=main.winfo_screenwidth()/4+230, y=390, width=180, height=20)

    def change_req(self,flag):
        if(self.old.get()=='' or self.new.get()=='' or self.confirm.get()==''):
            messagebox._show('Failed','Kindly fill all the details')
        else:
            self.fetch()
            self.details = self.conn.execute('Select name, password, acc_no, type, balance from atm where acc_no = ?',(self.ac,))
            for i in self.details:
                p = i[1]
            if self.old.get() == p :
                if self.new.get() == self.confirm.get():
                    self.label = Label(self.frame,text='Updated Pin',font=('Courier', 10, 'bold'))
                    self.label.place(x=main.winfo_screenwidth()/4+180, y=180, width=300, height=100)
                    self.conn.execute('Update atm set password = ? where acc_no=?', (self.new.get(), self.ac))
                    self.conn.commit()
                    self.remove_change_pin()
                    messagebox._show('Restart','Re-open your id')
                    main.destroy()

    def on_entry_click(self,event):
        self.entry = True
        if self.entry:
            self.entry = False
            self.old.delete(0,'end')
            self.old.insert(0,'')

    def on_entry_click2(self,event):
        self.entry = True
        if self.entry:
            self.entry = False
            self.new.delete(0,'end')
            self.new.insert(0,'')

    def on_entry_click3(self,event):
        self.entry = True
        if self.entry:
            self.entry = False
            self.confirm.delete(0,'end')
            self.confirm.insert(0,'')

    def history(self):
        self.entries()
        self.remove_change_pin()

        cur = self.conn.execute('select last_txn from atm where acc_no=?',(self.ac,))
        self.conn.commit()
        
        row = cur.fetchone()

        text= ""
        if row and row[0]:
            text = row[0]
        else:
            text = "No transactions yet"
            
        self.label = Label(self.frame, text=text, font=('Courier', 10, 'bold'))
        self.label.place(x=main.winfo_screenwidth()/4+180, y=180, width=300, height=100)

    def entries(self):
        try:
            self.amount.place_forget()
            self.submitButton.place_forget()
        except:
            pass

    def remove_change_pin(self):
        try:
            self.old.place_forget()
            self.new.place_forget()
            self.confirm.place_forget()
            self.submit2.place_forget()
        except:
            pass

main = Tk()
main.title('DI BANK')
window_height = main.winfo_screenheight()
window_width = main.winfo_screenwidth()

screen_width = main.winfo_screenwidth()
screen_height = main.winfo_screenheight()
x_cordinate = 0
y_cordinate = 0
main.geometry("{}x{}+{}+{}".format(window_width, window_height, x_cordinate, y_cordinate))

#FullScreenApp(main)
main.resizable(width=False, height=False)
icon = PhotoImage(file='bank.png')
main.tk.call('wm','iconphoto',main._w,icon)
interface = Atm(main)
main.mainloop()
