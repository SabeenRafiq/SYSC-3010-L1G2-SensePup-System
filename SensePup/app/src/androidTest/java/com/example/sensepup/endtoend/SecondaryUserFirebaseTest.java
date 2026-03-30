package com.example.sensepup.endtoend;

import static org.junit.Assert.assertEquals;

import com.google.firebase.database.DatabaseReference;
import com.google.firebase.database.FirebaseDatabase;

import org.junit.Ignore;
import org.junit.Test;

/**
 * Testing Secondary User Functions
 * Loading url
 */
public class SecondaryUserFirebaseTest {
    FirebaseDatabase database = FirebaseDatabase.getInstance();
    DatabaseReference dbIP = database.getReference("IPAddress");

    @Ignore
    public void testURL() throws InterruptedException {
        dbIP.child("address").get().addOnSuccessListener(dataSnapshot -> {
            String ipAddress = dataSnapshot.getValue(String.class);
            String url = "http://"+ipAddress+":8000/index.html";

            //livestream.loadUrl(url);

        });
    }

}
