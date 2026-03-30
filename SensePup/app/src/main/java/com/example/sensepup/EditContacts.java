package com.example.sensepup;

import android.os.Bundle;
import android.speech.tts.TextToSpeech;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.TextView;
import android.widget.Toast;

import androidx.activity.EdgeToEdge;
import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;

import com.google.firebase.database.DataSnapshot;
import com.google.firebase.database.DatabaseError;
import com.google.firebase.database.DatabaseReference;
import com.google.firebase.database.FirebaseDatabase;
import com.google.firebase.database.ValueEventListener;

import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

public class EditContacts extends AppCompatActivity {
    //Connect to firebase
    //Referenced from https://firebase.google.com/docs/database/android/start?_gl=1*n1dkqf*_up*MQ..*_ga*NjU3MjQxNDkwLjE3Njk5ODY5MzY.*_ga_CW55HF8NVT*czE3Njk5ODY5MzYkbzEkZzAkdDE3Njk5ODY5MzYkajYwJGwwJGgw#java
    FirebaseDatabase database = FirebaseDatabase.getInstance();
    DatabaseReference dbContacts = database.getReference("EmergencyContacts");

    private int counter =0;

    //TTS global var Referenced from https://www.tutorialspoint.com/android/android_text_to_speech.htm
    TextToSpeech tts;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
        setContentView(R.layout.activity_edit_contacts);
        updateContacts(false);

        //take in contacts data and save to firebase
        Button save_contact = (Button) findViewById(R.id.button_save_info);
        Button reset_contact = (Button) findViewById(R.id.button_clear);

        //Referenced from https://www.tutorialspoint.com/android/android_text_to_speech.htm
        //initialize text to speech
        tts = new TextToSpeech(EditContacts.this, status -> {
            if(status != TextToSpeech.ERROR) {
                tts.setLanguage(Locale.US);
                //first time open message
                String message = "Add contacts by typing in a name and contact information into the fields at the bottom of the screen and pressing the green button. To reset information press the red button at the bottom of the screen";
                tts.speak(message, TextToSpeech.QUEUE_FLUSH, null, null);
            }
        });

        save_contact.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                if (counter < 8){
                    EditText name_input = findViewById(R.id.name_input);
                    String contact_name = name_input.getText().toString();
                    EditText phone_number_input = findViewById(R.id.phone_number_input);
                    String contact_phone = phone_number_input.getText().toString();

                    //Hashmap to store information in pairs
                    Map<String, Object> information = new HashMap<>();
                    information.put("name", contact_name);
                    information.put("phoneNumber", contact_phone);

                    if ((!contact_name.isEmpty()) && (!contact_phone.isEmpty())) {
                        //update firebase
                        dbContacts.push().updateChildren(information);
                        name_input.setText("");
                        phone_number_input.setText("");
                        Toast.makeText(EditContacts.this, "Contact Saved", Toast.LENGTH_SHORT).show();
                        tts.speak("Contact Saved", TextToSpeech.QUEUE_FLUSH, null, null);
                    }

                    //read data from firebase and reflect lastest data in tableview
                    updateContacts(false);
                }

            }
        });

        reset_contact.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                Map<String, Object> information = new HashMap<>();
                information.put("name", "");
                information.put("phoneNumber", "0");

                dbContacts.removeValue();
                counter = 0;
                dbContacts.child("randKey").setValue(information);

                updateContacts(true);
                Toast.makeText(EditContacts.this, "Contacts Reset", Toast.LENGTH_SHORT).show();                        tts.speak("Contact Saved", TextToSpeech.QUEUE_FLUSH, null, null);
                tts.speak("Contact Reset", TextToSpeech.QUEUE_FLUSH, null, null);

            }
        });

    }

    public void updateContacts(boolean reset) {
        TextView name1 = findViewById(R.id.name1);
        TextView number1 = findViewById(R.id.number1);
        TextView name2 = findViewById(R.id.name2);
        TextView number2 = findViewById(R.id.number2);
        TextView name3 = findViewById(R.id.name3);
        TextView number3 = findViewById(R.id.number3);
        TextView name4 = findViewById(R.id.name4);
        TextView number4 = findViewById(R.id.number4);
        TextView name5 = findViewById(R.id.name5);
        TextView number5 = findViewById(R.id.number5);
        TextView name6 = findViewById(R.id.name6);
        TextView number6 = findViewById(R.id.number6);
        TextView name7 = findViewById(R.id.name7);
        TextView number7 = findViewById(R.id.number7);
        TextView name8 = findViewById(R.id.name8);
        TextView number8 = findViewById(R.id.number8);
        //update contacts in edit_contacts view
        dbContacts.addValueEventListener(new ValueEventListener() {
            @Override
            public void onDataChange(DataSnapshot snapshot){
                int i = 1;
                counter = 0;
                if (!reset && snapshot.exists()) {
                    for (DataSnapshot contactSnapshot : snapshot.getChildren()) {
                        String name = contactSnapshot.child("name").getValue(String.class);
                        String phoneNumber = contactSnapshot.child("phoneNumber").getValue(String.class);
                        if (name.equals("")){
                            continue;
                        }
                        else if(i==1){
                            name1.setText(name);
                            number1.setText(phoneNumber);
                        }
                        else if (i==2){
                            name2.setText(name);
                            number2.setText(phoneNumber);
                        }
                        else if (i==3) {
                            name3.setText(name);
                            number3.setText(phoneNumber);
                        }
                        else if (i==4) {
                            name4.setText(name);
                            number4.setText(phoneNumber);
                        }
                        else if (i==5) {
                            name5.setText(name);
                            number5.setText(phoneNumber);
                        }
                        else if (i==6) {
                            name6.setText(name);
                            number6.setText(phoneNumber);
                        }
                        else if (i==7) {
                            name7.setText(name);
                            number7.setText(phoneNumber);
                        }
                        else if (i==8) {
                            name8.setText(name);
                            number8.setText(phoneNumber);
                        }
                        i++;
                        counter++;
                    }
                }
                if(reset){
                    name1.setText("");
                    number1.setText("");
                    name2.setText("");
                    number2.setText("");
                    name3.setText("");
                    number3.setText("");
                    name4.setText("");
                    number4.setText("");
                    name5.setText("");
                    number5.setText("");
                    name6.setText("");
                    number6.setText("");
                    name7.setText("");
                    number7.setText("");
                    name8.setText("");
                    number8.setText("");
                }
            }
            @Override
            public void onCancelled(@NonNull DatabaseError error) {
                Toast.makeText(EditContacts.this, "Error: Unable to Connect to Database", Toast.LENGTH_SHORT).show();
            }
        });
    }
    
}