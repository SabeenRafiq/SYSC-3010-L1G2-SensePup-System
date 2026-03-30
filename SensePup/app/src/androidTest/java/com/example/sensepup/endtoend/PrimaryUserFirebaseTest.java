package com.example.sensepup.endtoend;

import android.os.SystemClock;

import androidx.test.ext.junit.runners.AndroidJUnit4;

import org.junit.Test;
import org.junit.runner.RunWith;

import static org.junit.Assert.*;

import com.google.firebase.database.DatabaseReference;
import com.google.firebase.database.FirebaseDatabase;

import java.util.HashMap;
import java.util.Map;

/**
 * Testing Primary User Functions
 * testStartPauseDB - Test uploading data to firebase, and reading if value is the same as expected
 * testHelpRequested - Test uploading data to firebase, and reading if value is the same as expected
 */
@RunWith(AndroidJUnit4.class)
public class PrimaryUserFirebaseTest {
    @Test
    public void testStartPauseDB() throws InterruptedException {
        //Connect Firebase
        FirebaseDatabase database = FirebaseDatabase.getInstance();
        DatabaseReference dbStartPause = database.getReference("StartPause");

        //expected value
        long timestamp = System.currentTimeMillis();
        int latitude = 1111;
        int longitude = 2222;
        Boolean isRequested = true;

        //upload data
        Map<String, Object> help_data = new HashMap<>();
        help_data.put("isRequested", true);
        help_data.put("lat", latitude);
        help_data.put("long", longitude);
        help_data.put("timestamp", timestamp);

        SystemClock.sleep(2000);

        //check if uploaded data equals expected data
        dbStartPause.get().addOnSuccessListener(dataSnapshot -> {
            Map<String, Object> data = (Map<String, Object>) dataSnapshot.getValue();
            assertEquals(timestamp, data.get("timestamp"));
            assertEquals(latitude, data.get("lat"));
            assertEquals(longitude, data.get("long"));
            assertEquals(isRequested, data.get("isRequested"));
        });
    }

    @Test
    public void testHelpRequested() throws InterruptedException {
        //Connect Firebase
        FirebaseDatabase database = FirebaseDatabase.getInstance();
        DatabaseReference dbStartPause = database.getReference("HelpRequested");

        //expected value
        long timestamp = System.currentTimeMillis();
        String value = "start";

        //upload data
        Map<String, Object> pause_data = new HashMap<>();
        pause_data.put("timestamp", timestamp);
        pause_data.put("value", value);
        dbStartPause.setValue(pause_data);

        SystemClock.sleep(2000);

        //check if uploaded data equals expected data
        dbStartPause.get().addOnSuccessListener(dataSnapshot -> {
            Map<String, Object> data = (Map<String, Object>) dataSnapshot.getValue();
            assertEquals(timestamp, data.get("timestamp"));
            assertEquals(value, data.get("value"));
        });
    }

}