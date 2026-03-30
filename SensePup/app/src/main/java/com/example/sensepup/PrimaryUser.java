package com.example.sensepup;

import android.Manifest;
import android.content.pm.PackageManager;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.location.Location;
import android.os.Bundle;
import android.os.Handler;
import android.speech.tts.TextToSpeech;
import android.view.KeyEvent;
import android.view.View;
import android.widget.Button;
import android.widget.Toast;
import android.widget.ToggleButton;

import androidx.activity.EdgeToEdge;
import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.app.ActivityCompat;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;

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

public class PrimaryUser extends AppCompatActivity {

    private int gps_permission;
    //GPS Location Variables: Referenced from https://developer.android.com/develop/sensors-and-location/location/retrieve-current
    private FusedLocationProviderClient fusedLocationClient;

    //Connect to firebase
    //Referenced from https://firebase.google.com/docs/database/android/start?_gl=1*n1dkqf*_up*MQ..*_ga*NjU3MjQxNDkwLjE3Njk5ODY5MzY.*_ga_CW55HF8NVT*czE3Njk5ODY5MzYkbzEkZzAkdDE3Njk5ODY5MzYkajYwJGwwJGgw#java
    FirebaseDatabase database = FirebaseDatabase.getInstance();
    DatabaseReference dbStartPause = database.getReference("StartPause");
    DatabaseReference dbHelp = database.getReference("HelpRequested");

    public int downKeyCount = 0;

    //TTS global var Referenced from https://www.tutorialspoint.com/android/android_text_to_speech.htm
    TextToSpeech tts;
    private ValueEventListener dbStartPauseListener;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
        setContentView(R.layout.activity_primary_user);

        //GPS: Create object for fusedLocationClient Referenced from https://developer.android.com/develop/sensors-and-location/location/retrieve-current
        fusedLocationClient = LocationServices.getFusedLocationProviderClient(this);

        //Ask for gps location access now instead of when in emergency
        requestPermission();

        //Referenced from https://www.tutorialspoint.com/android/android_text_to_speech.htm
        //initialize text to speech
        tts = new TextToSpeech(PrimaryUser.this, status -> {
            if(status != TextToSpeech.ERROR) {
                tts.setLanguage(Locale.US);
                //first time open message
                String message = "Start and pause sense pup by pressing the volume up button, or request help by pressing the volume down button 5 times consecutively.";
                tts.speak(message, TextToSpeech.QUEUE_FLUSH, null, null);
            }
        });

        //Buttons
        ToggleButton start_pause_button = (ToggleButton) findViewById(R.id.start_pause_button);
        ToggleButton help_button = (ToggleButton) findViewById(R.id.help_button);

        //Detect if button clicked and take appropriate action
         dbStartPauseListener = new ValueEventListener() {
            @Override
            public void onDataChange(@NonNull DataSnapshot snapshot) {
                //db pause = button start = checked off
                //db start = button pause = checked on
                if (snapshot.getValue(String.class).equals("start")) {
                    start_pause_button.setChecked(true);
                    start_pause_button.setBackgroundTintList(ColorStateList.valueOf(Color.parseColor("#4887F8")));

                } else {
                    start_pause_button.setChecked(false);
                    start_pause_button.setBackgroundTintList(ColorStateList.valueOf(Color.parseColor("#9AFD7D")));
                }
            }

            @Override
            public void onCancelled(@NonNull DatabaseError error) {
                //Ignore
            }
        };
        dbStartPause.child("value").addValueEventListener(dbStartPauseListener);

        dbHelp.child("isRequested").addValueEventListener(new ValueEventListener() {
            @Override
            public void onDataChange(@NonNull DataSnapshot snapshot) {
                //db pause = button start = checked off
                //db start = button pause = checked on
                if(snapshot.getValue(Boolean.class) == true){
                    help_button.setChecked(true);
                    help_button.setBackgroundTintList(ColorStateList.valueOf(Color.parseColor("#FF1457")));

                }
                else if (snapshot.getValue(Boolean.class) == false){
                    help_button.setChecked(false);
                    help_button.setBackgroundTintList(ColorStateList.valueOf(Color.parseColor("#FF3E3E")));
                }
            }

            @Override
            public void onCancelled(@NonNull DatabaseError error) {
                //Ignore
            }
        });

        //toggle button referenced from https://developer.android.com/develop/ui/views/components/togglebutton
        start_pause_button.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                boolean isChecked = ((ToggleButton) v).isChecked();
                if (isChecked) {
                    // START REQUESTED
                    //send message to robot to start (send to firebase)

                    Map<String, Object> pause_data = new HashMap<>();
                    pause_data.put("timestamp", System.currentTimeMillis());
                    pause_data.put("value", "start");
                    dbStartPause.setValue(pause_data);

                    //change button color to blue (since it will toggle to pause)
                    //start_pause_button.setBackgroundTintList(ColorStateList.valueOf(Color.parseColor("#4887F8")));
                    Toast.makeText(PrimaryUser.this, "Start Requested", Toast.LENGTH_SHORT).show();
                    tts.speak("Start Requested", TextToSpeech.QUEUE_FLUSH, null, null);

                } else {
                    // PAUSE REQUESTED
                    //send message to robot to pause (send to firebase)
                    Map<String, Object> start_data = new HashMap<>();
                    start_data.put("timestamp", System.currentTimeMillis());
                    start_data.put("value", "pause");
                    dbStartPause.setValue(start_data);

                    //change button color to green (since it will toggle to start)
                    //start_pause_button.setBackgroundTintList(ColorStateList.valueOf(Color.parseColor("#9AFD7D")));
                    Toast.makeText(PrimaryUser.this, "Pause Requested", Toast.LENGTH_SHORT).show();
                    tts.speak("Pause Requested", TextToSpeech.QUEUE_FLUSH, null, null);

                }
            }
        });

        help_button.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                boolean isChecked = ((ToggleButton) v).isChecked();
                if (isChecked) {
                    Toast.makeText(PrimaryUser.this, "HELP REQUESTED", Toast.LENGTH_SHORT).show();
                    tts.speak("Help Requested", TextToSpeech.QUEUE_FLUSH, null, null);

                    help_button_gps();
                }
                else
                {
                    Toast.makeText(PrimaryUser.this, "HELP CANCELLED", Toast.LENGTH_SHORT).show();
                    tts.speak("Help Cancelled", TextToSpeech.QUEUE_FLUSH, null, null);

                    Map<String, Object> help_data = new HashMap<>();
                    help_data.put("isRequested", false);
                    help_data.put("lat", 0);
                    help_data.put("long", 0);
                    help_data.put("timestamp", System.currentTimeMillis());
                    //send message to robot to set off emergency message and lights (update firebase)
                    dbHelp.setValue(help_data);
                }
            }

        });

    }

    // Referenced from https://developer.android.com/develop/sensors-and-location/location/permissions/runtime?_gl=1*1ezak4i*_up*MQ..*_ga*MzAwNzU1Nzk1LjE3NzMxNzQ4ODk.*_ga_6HH9YJMN9M*czE3NzMxNzQ4ODgkbzEkZzAkdDE3NzMxNzQ4ODgkajYwJGwwJGg2NzI0ODU2NzQ.
    // And referenced from https://developer.android.com/training/permissions/requesting
    // If permission not already granted then request permission (This method is called at start of program to avoid having to ask for location permission during an emergency)
    // Only request fine location as coarse location(city etc.) will not be helpful for us
    private void requestPermission() {
        if (ActivityCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION) != PackageManager.PERMISSION_GRANTED) {

            ActivityCompat.requestPermissions(this, new String[]{Manifest.permission.ACCESS_FINE_LOCATION}, gps_permission);
        }
    }

    //Referenced from https://developer.android.com/develop/sensors-and-location/location/retrieve-current?_gl=1*d7xmxh*_up*MQ..*_ga*MzAwNzU1Nzk1LjE3NzMxNzQ4ODk.*_ga_6HH9YJMN9M*czE3NzMxNzQ4ODgkbzEkZzAkdDE3NzMxNzQ4ODgkajYwJGwwJGg2NzI0ODU2NzQ.
    private void help_button_gps() {
        //if permission for fine location is given then upload gps data else give error Toast
        if (ActivityCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED ) {
            fusedLocationClient.getLastLocation().addOnSuccessListener(this,new OnSuccessListener<Location>() {
                @Override
                public void onSuccess(Location location) {
                    if (location != null) {
                        //Get location data and upload
                        Map<String, Object> help_data = new HashMap<>();
                        help_data.put("isRequested", true);
                        help_data.put("lat", location.getLatitude());
                        help_data.put("long", location.getLongitude());
                        help_data.put("timestamp", System.currentTimeMillis());
                        //send message to robot to set off emergency message and lights (update firebase)
                        dbHelp.setValue(help_data);
                        //Toast.makeText(PrimaryUser.this, "Location Updated", Toast.LENGTH_SHORT).show();
                    } else {
                        //update help requested to true, but with 0 lat and long since they are not available
                        Map<String, Object> help_data = new HashMap<>();
                        help_data.put("isRequested", true);
                        help_data.put("lat", 0);
                        help_data.put("long", 0);
                        help_data.put("timestamp", System.currentTimeMillis());
                        //send message to robot to set off emergency message and lights (update firebase)
                        dbHelp.setValue(help_data);
                        Toast.makeText(PrimaryUser.this, "Error: Location Not Available", Toast.LENGTH_SHORT).show();
                    }
                }
            });
        }
        else{
            //update help requested to true, but with 0 lat and long since they are not available
            Map<String, Object> help_data = new HashMap<>();
            help_data.put("isRequested", true);
            help_data.put("lat", 0);
            help_data.put("long", 0);
            help_data.put("timestamp", System.currentTimeMillis());
            //send message to robot to set off emergency message and lights (update firebase)
            dbHelp.setValue(help_data);
            Toast.makeText(PrimaryUser.this, "Error: Location Not Available", Toast.LENGTH_SHORT).show();
        }
    }

    //Method to check if volume button pressed
    //Referenced from: https://developer.android.com/media/legacy/media-buttons
    // and: https://developer.android.com/reference/android/view/KeyEvent
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        if ((keyCode == KeyEvent.KEYCODE_VOLUME_UP)){
            //Toggle start/pause button
            ToggleButton start_pause_button = (ToggleButton) findViewById(R.id.start_pause_button);
            start_pause_button.performClick();
            return true;
        }
        //Referenced from: https://developer.android.com/reference/android/os/SystemClock
        if ((keyCode == KeyEvent.KEYCODE_VOLUME_DOWN)){
            //Call function to update help button only if down button pressed 5 times
            downKeyCount++;

            if (downKeyCount >= 5) {
                ToggleButton help_button = (ToggleButton) findViewById(R.id.help_button);
                help_button.performClick();
                downKeyCount = 0;
            }

            //Referenced from https://developer.android.com/reference/android/os/Handler
            //If downkey gap between clicks is more than 5 seconds reset counter
            new Handler().postDelayed(new Runnable() {
                @Override
                public void run() {
                    downKeyCount = 0;
                }
            }, 5000);

            return true;
        }
        return super.onKeyDown(keyCode, event);
    }
}