from . import Request as rq

from datetime import date, datetime, timedelta
import csv
import json


class TickerCatalogManager():
    #Κλασση tickercatalogmanager:
    #τι ειναι; πρεοτυπο ενος διαχειριστη tickers του sp500
    #τι εχει; 1)τον καταλογο με τις μετοχες του sp 500 
    #         2)την χρονικη στιγμη οπου εγινε ελεγχος για τον αν ο καταλογος 
    #           χρειαζεται ανανεωση
    #         3) Την χρονικη στιγμη οπου εγινε η ανανεωση
    #τι κανει; 1)download_catalog
    #          2)set_initial_dates
    #          3)save_catalog
    #          4)save_dates
    #          5)load_csv_catalog
    #          6)load_dates
    #          7)check_catalog

    #Πως θα τη χρησιμοποιησεις;
    #Αρχικα θα γινει το download των tickers πρωτη φορα & και θα θεσουμε τις ημερομηνιες
    #την ημερα που θα γινει το πρωτο download.Επειτα θα κανουμε save τις ημερομηνιες σε ενα 
    #αρχειο JSON και τον καταλογο θα τον κανουμε save σε ενα αρχειο csv.
    #Απο εκει και περα η εφαρμογη μπορει να προχωρησει στα επομενα βηματα.
    #ΑΛΛΑ, αυτο που καναμε ειναι οτι θα καλεσουμε την check_catalog ωστε να ελεγχουμε, αν χρειαζεται
    #καποια ανανεωση το catalog ωστε να δωσουμε καταλληλα δεδομενα στην επομενη κλαση

    #-----------------
    #download_catalog:
    #-----------------
        
        #αναθετει στην μεταβλητη tickers ενα pd.series οπου προηλθε απο table
        #που υπηρχε στο wikipedia με τις μετοχες του SP500 μεσω request
        
        #Επειτα, μετατρεπει τα στοιχεια του pd.series σε str
        #αφαιρει κενα, τα κανει κεφαλαια, και αντικαθιστα τις τελειες με - 
        #ωστε να ειναι συμβατα με το yahoo finance, και στο τελος το μεταρεπει σε list

    #-----------------
    #set_initial_dates
    #-----------------

        #σκοπος αυτης τη συναρτησης ειναι να χρησιμοποιηθει μονο μια φορα μετα 
        #το πρωτο download, ωστε η  χρονικες στιγμες (last_checked, και Last_updated να παρουν τιμες)
        #η συναρτηση δεχεται σαν ορισμα μια ημερομηνια σε μορφη string Και format Y-m-d
        #κανει ελεγχο  για type, επειτα μετρεαπρει το string σε dateime.date με try&except ωστε ο χρηστης
        #να χρειαστει αν δωσει το καταλληλο format
        #κανει ελεγχο για future dates και πεταει valuerror
        #και τελος δινει τηην παραμετρο current date ως τιμη στα attributes ενος αντικειμενου τυπου tickercatalog
 
 
    #----------------
    #save_csv_catalog
    #----------------

        #Σκοπος αυτης της συναρτησης ειναι να αποθηκευσει τον catalog σε ενα csv file ωστε να μπορει
        #να χρησιμοποιηθει απο την εφαρμογει χωρις να χρειαζεται να κανει καθε φρα request στην wikipedia
        #καθε φορα που ανοιγει
        #οποτε αρχικα κανει τους απαριτητους ελεγχους για την παραμετρο filepath
        #μετα ελεγχει αν το catalog ειναι list  και αν ειναι αδειο list,
        # γιατι η συναρτησει θα κληθει μετα απο Load
        #επειτα δημιουργει το αρχειο, και γραφει πανω του σε καθε row το καθε στοιχειο τους list
        #τελος επιστρεφει το file path



    #----------
    #save_dates
    #----------

        #ο σκοπος της save_date ειναι να αποθηκευει τις ημερομηνιες σε ενα ενα αρχειο JSON,
        #αρχικα κανει τους απαραιτητους ελεγχους για την παραμετρο που θα της δωθει το filepath
        #επειτα κανει ελεγχο αν η ημερομηνιες που αποθηκευσει ειναι type datetime.date,
        #αυτο γινεται γιατι το save θα χρησιμοποιηει μετα απο το load των ημερομηνιων
        #τελος τοποθετει τις ημεορμηνιες μεσα σε ενα λεκικο, δημιουργει το αρχειο,
        #βαζει τις ημερομηνιες μεσα και επιστρεφει το file_path


    #------------
    #load_catalog
    #------------

        #σκοπος αυτης τη συναρτησης ειναι να κανει load το csv και να το μετατρεψει ξανα σε λιστα
        #ωστε να μπορεσουμε να το χρησιμοποιησουμε.Πως το κανει ομως;
        #αρχικα κανεις τους απαραιτητους ελεγχους για το filepath
        #επειτα, ανοιγει το αρχειο θα το διαβαζει, αναθετει στο attribute της κλασης 
        #ορισμα ως κενη λιστα γιατι θυμησου με το δημιουργησεις ενα αντικειμενο τυπου 
        #tiickeatalomanager το catalog εχει την τιμη None
        #και τελος για καθε γραμμη του csv γεμιζη την λιστα και επιστρεφει τον catalog

    #-----------
    #load_dates
    #-----------
        
        #σκοπος αυτης της συναρτησης ιεναι να κανει Load τα dates και να τα μετρεψει σε καταλληλει μορφη
        #ωστε να μπορεσουμε να τα χρησιμοποιησουμε
        #αρχικα κανει ελεγχους για το file_path
        #επειτ ανοιγει το αρχειο το διαβαζει και μετρεαπει τα dates απο strings Σε datetime.date
        #και τα επιστρεφει μεσα σε ενα λεξικο

    #-------------
    #check_catalog
    #-------------

        #σκοπος αυτης τςη συναρτησης ειναι να ελεγχει αν εχουν περασει 7 μερες απο τον 
        #προηγουμενο ελεγχο.Αν ΝΑΙ τοτε γιενται ελεγχος του catalog, αν υπαρχει διαφορα τοτε
        #δημιουργειται και αποθηκευεται καινουργιος καταλογος και ανανεωνονται οι ημερομηνιες, 
        #αν δεν υπαρχει διαφορα, τοτε απλα ανανεωτεια η χρονικη στιγμη οπου εγινε ο ελεγχος και αποθηκευεται
        # αν δεν εχουν περασει 7 μερες δεν γινεται τιποτα. Πως γινονται ομως ολα αυτα;
        #Αρχικα γινεται ελεγχος για τα paths (catalog_path,date_path), επειτα γινεται το load
        #των dates αν μιλαμε για τον πρωτο ελεγχο τοτε οι ημερομηνιες θα εχουν τιμες απο το
        #set_initial_dates, μετα γινεται ο ελεγχος αν σημερα- την τελευται ημερομηνια που εγινε ελεγχος
        #εχουν περασει 7 μερες τοτε γινεται ο παρακατω ελεγχος.
        #              Στην μεταβλητη old_catalog αναθετουμε την επιστροφη της load_csv_catalog
        #              Οπου θα επιστρεψει την λιστα που ειχε γινει save, αρα o self.catalog(λιστα) = old_catalog
        #              Επειτα θα κανουμε download νεο catalog και ο self.catalog θα ανατεθει στο new_catalog
        #              αρα ο Self.catalog = new_catalog  και o Old_catalog δειχνει στην παλια λιστα
        #              Αν υπαρχει διαφορα καλουμε την save_catalog οπου θα αποθηκευσει το new_catalog 
        #              γιατι αυτη η μεταβλητη πλεον δειχνει ο self.catalog
        #              και θα ανανεωσουμε την last_updated με today
        #              επειτα ανανενουμε την last_checked με today
        #              και αποθηκευουμε τα dates

    def __init__(self):
        self.last_checked = None
        self.last_updated = None
        self.catalog = None
        

    def download_catalog(self):

        tickers_series = rq.request_url()
        
        self.catalog = tickers_series.astype(str).str.strip().str.upper().str.replace(".", "-", regex=False).to_list()

        
        return self.catalog
    
    def set_initial_dates(self,current_date):
        if not isinstance(current_date,str):
            raise TypeError("Current Date must be a string in the format %Y-%m-%d")
        
        try:

            current_date = datetime.strptime(current_date,"%Y-%m-%d").date()
        
        except ValueError: 
            raise ValueError("Dates must be in this format: %Y-%m-%d ")

        if current_date> date.today():
            raise ValueError("Current date cannot be in the future")
        
        self.last_checked = current_date
        self.last_updated = current_date

        
    
    def save_catalog(self,file_path):
        if not isinstance(file_path, str):
            raise TypeError("File path must be a string")

        file_path = file_path.strip()

        if not file_path:
            raise ValueError("File path should not be empty")

            
        if not isinstance(self.catalog, list):
            raise TypeError("Catalog should be a list")
        
        if not self.catalog:
            raise ValueError("Catalog should not be empty")
        
        
        with open(file_path,"w",newline='',encoding= "utf-8") as file:
            writer = csv.writer(file)
            for i in self.catalog:
                writer.writerow([i])

        return file_path


    def save_dates(self,file_path):
        if not isinstance(file_path, str):
            raise TypeError("File path must be a string")

        file_path = file_path.strip()

        if not file_path:
            raise ValueError("File path should not be empty")
        
        if not isinstance(self.last_checked, date):
            raise TypeError("last_checked must be a date")

        if not isinstance(self.last_updated, date):
            raise TypeError("last_updated must be a date")

        dates = {"Last_Checked": self.last_checked.isoformat(),"Last_Updated":self.last_updated.isoformat()}

        with open(file_path,"w",encoding="utf-8") as file:
            json.dump(dates,file)

        return file_path

    def load_csv_catalog(self,file_path):
        if not isinstance(file_path, str):
            raise TypeError("File path must be a string")

        file_path = file_path.strip()

        if not file_path:
            raise ValueError("File path should not be empty")

        with open(file_path, "r", encoding="utf-8") as file:
            csv_reader =csv.reader(file)

            self.catalog = []

            for row in csv_reader:
                if row:
                    self.catalog.append(row[0])

        return self.catalog
    
    def load_dates(self,file_path):
        if not isinstance(file_path, str):
            raise TypeError("File path must be a string")

        file_path = file_path.strip()

        if not file_path:
            raise ValueError("File path should not be empty")

        with open(file_path,"r",encoding="utf-8") as file:
            dates = json.load(file)

        self.last_checked = date.fromisoformat(dates["Last_Checked"])
        self.last_updated = date.fromisoformat(dates["Last_Updated"])


        return {"Last_Checked": self.last_checked,"Last_Updated": self.last_updated}




    
    def check_catalog(self,catalog_path,dates_path):
        if not isinstance(catalog_path, str):
            raise TypeError("File path must be a string")   #εδω θα βαλεςι helper
         
        if not isinstance(dates_path, str):
            raise TypeError("File path must be a string")

        
        catalog_path = catalog_path.strip()
        dates_path = dates_path.strip()

        if not catalog_path:
            raise ValueError("File path should not be empty")
        
        if not dates_path:
            raise ValueError("File path should not be empty")
        
        self.load_dates(dates_path)

        today = date.today()

        

        if  today- self.last_checked >= timedelta(days = 7):
            old_catalog = self.load_csv_catalog(catalog_path)

            new_catalog = self.download_catalog()

            if set(old_catalog)!= set(new_catalog):
                self.save_catalog(catalog_path)
                self.last_updated = today

                
            self.last_checked = today
            self.save_dates(dates_path)

    
 
 

        
    





    