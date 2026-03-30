package com.example.sensepup;

//Imports
import android.Manifest;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.location.Location;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.speech.tts.TextToSpeech;
import android.telephony.SmsManager;
import android.util.Base64;
import android.view.HapticFeedbackConstants;
import android.view.View;

import androidx.activity.EdgeToEdge;
import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.contract.ActivityResultContracts;
import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;

//For buttons
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.EditText;
import android.widget.TextView;
import android.widget.Toast;
import android.widget.ToggleButton;

//To detect volume button clicks
import android.view.KeyEvent;

import com.google.android.gms.location.FusedLocationProviderClient;
import com.google.android.gms.location.LocationServices;
import com.google.android.gms.tasks.OnSuccessListener;
import com.google.firebase.database.DataSnapshot;
import com.google.firebase.database.DatabaseError;
import com.google.firebase.database.DatabaseReference;
import com.google.firebase.database.FirebaseDatabase;
import com.google.firebase.database.ValueEventListener;

import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

public class MainActivity extends AppCompatActivity {

    //Connect to firebase
    //Referenced from https://firebase.google.com/docs/database/android/start?_gl=1*n1dkqf*_up*MQ..*_ga*NjU3MjQxNDkwLjE3Njk5ODY5MzY.*_ga_CW55HF8NVT*czE3Njk5ODY5MzYkbzEkZzAkdDE3Njk5ODY5MzYkajYwJGwwJGgw#java
    FirebaseDatabase database = FirebaseDatabase.getInstance();
    DatabaseReference dbStartPause = database.getReference("StartPause");
    DatabaseReference dbHelp = database.getReference("HelpRequested");
    DatabaseReference dbAppActivity = database.getReference("AppActivity");

    //TTS global var Referenced from https://www.tutorialspoint.com/android/android_text_to_speech.htm
    TextToSpeech tts;
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);


        //*****     SETUP PAGE     ***** //

        setContentView(R.layout.setup_page);


        //create database node reference for for current phone
        DatabaseReference curr_instance = dbAppActivity.push();
        //delete node if app disconnected
        //Referenced from: https://firebase.google.com/docs/reference/android/com/google/firebase/database/OnDisconnect
        curr_instance.onDisconnect().removeValue();

        //Synchronize phones. If no table AppActivity exists then no phones active so reset values, else do not reset values
        dbAppActivity.addValueEventListener(new ValueEventListener() {
            @Override
            public void onDataChange(@NonNull DataSnapshot snapshot) {
                if (!snapshot.exists()) {
                //Not my table to reset, just here to test
                /*
                Map<String, Object> init = new HashMap<>();
                init.put("timestamp", 1772487937.819167);
                init.put("address", "192.168.2.148");
                dbIP.setValue(init);
                */

                //setup initial database values
                Map<String, Object> init_start_pause = new HashMap<>();
                init_start_pause.put("timestamp", System.currentTimeMillis());
                init_start_pause.put("value", "pause");


                dbStartPause.setValue(init_start_pause);

                Map<String, Object> init_help_data = new HashMap<>();
                init_help_data.put("isRequested", false);
                init_help_data.put("lat", 0);
                init_help_data.put("long", 0);
                init_help_data.put("timestamp", System.currentTimeMillis());

                dbHelp.setValue(init_help_data);

                //For Testing purposes (don't want to reset contacts each time app is opened)
                //Map<String, Object> init_contacts = new HashMap<>();
                //init_contacts.put("name", "");
                //init_contacts.put("phoneNumber", "");
                //dbContacts.setValue(init_contacts);
                }
                //Add current phone instance to table
                curr_instance.setValue(true);
            }
            @Override
            public void onCancelled(@NonNull DatabaseError error) {
            }

        });

        //Buttons Referenced from https://developer.android.com/develop/ui/views/components/button#java
        //Buttons on setup page
        Button primary_user_button = (Button) findViewById(R.id.primary_user_button);
        Button secondary_user_button = (Button) findViewById(R.id.secondary_user_button);
        Button edit_contacts_button = (Button) findViewById(R.id.edit_contacts_button);

        //Referenced from https://www.tutorialspoint.com/android/android_text_to_speech.htm
        //initialize text to speech
        tts = new TextToSpeech(MainActivity.this, status -> {
            if(status != TextToSpeech.ERROR) {
                tts.setLanguage(Locale.US);
                //first time open message
                String message = "Welcome to Sense pup Home Page. Select primary user, secondary user, or edit contacts. To select primary user press the volume up button or tap the button.";
                tts.speak(message, TextToSpeech.QUEUE_FLUSH, null, null);
            }
        });

        //Detect if button clicked and show appropriate view

        //*****     PRIMARY USER     ***** //
        primary_user_button.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                //Play audio message
                tts.speak("Primary User Selected", TextToSpeech.QUEUE_FLUSH, null, null);
                //referenced from https://developer.android.com/guide/components/intents-filters
                Intent primaryUser = new Intent(MainActivity.this, PrimaryUser.class);
                startActivity(primaryUser);
            }
        });

        //*****     SECONDARY USER     ***** //
        secondary_user_button.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                //Play audio message
                tts.speak("Secondary User Selected", TextToSpeech.QUEUE_FLUSH, null, null);

                Intent secondaryUser = new Intent(MainActivity.this, SecondaryUser.class);
                startActivity(secondaryUser);
            }
        });

        //*****     EDIT CONTACTS     ***** //
        edit_contacts_button.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                //Play audio message
                tts.speak("Edit Contacts Selected", TextToSpeech.QUEUE_FLUSH, null, null);

                Intent editContacts = new Intent(MainActivity.this, EditContacts.class);
                startActivity(editContacts);
            }
        });

    }
    //when back on home page https://developer.android.com/guide/components/activities/activity-lifecycle
    @Override
    protected void onResume() {
        super.onResume();
        tts.speak("Sense pup home page", TextToSpeech.QUEUE_FLUSH, null, null);

    }
    //shutdown/destroy tts
    @Override
    public void onDestroy() {
        if(tts !=null){
            tts.stop();
            tts.shutdown();
        }
        super.onDestroy();
    }

    //private static int getAppActivity(DataSnapshot snapshot) {
    //    int appActivity = snapshot.getValue(Integer.class);
    //    return appActivity;
    //}

    //Referenced from https://developer.android.com/guide/components/activities/activity-lifecycle
    //@Override
    //protected void onStop() {
    //    //When app closed reset to 0
    //    dbAppActivity.child("active").setValue(0);
    //    super.onStop();

    //}

    //Method to check if volume button pressed
    //Referenced from: https://developer.android.com/media/legacy/media-buttons
    // and: https://developer.android.com/reference/android/view/KeyEvent
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        if ((keyCode == KeyEvent.KEYCODE_VOLUME_UP)) {
            //Play audio message
            tts.speak("Primary User Selected", TextToSpeech.QUEUE_FLUSH, null, null);
            Intent primaryUser = new Intent(MainActivity.this, PrimaryUser.class);
            startActivity(primaryUser);
            return true;
        }
        return super.onKeyDown(keyCode, event);
    }
}