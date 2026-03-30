package com.example.sensepup.endtoend;

import static org.junit.Assert.assertEquals;

import android.os.SystemClock;

import com.google.firebase.database.DatabaseReference;
import com.google.firebase.database.FirebaseDatabase;

import org.junit.Test;

import java.util.HashMap;
import java.util.Map;

/**
 * Testing Edit Contacts Functions
 * testContacts - Test uploading data to firebase, and reading if value is the same as expected
 */
public class EditContactsFirebaseTest {

    @Test
    public void testContacts() throws InterruptedException {

        FirebaseDatabase database = FirebaseDatabase.getInstance();
        DatabaseReference dbContacts = database.getReference("EmergencyContacts");
        //expected values
        String contact_name = "sample";
        String contact_phone = "sample@gmail.com";

        Map<String, Object> information = new HashMap<>();
        information.put("name", contact_name);
        information.put("phoneNumber", contact_phone);
        dbContacts.child("Test").updateChildren(information);

        SystemClock.sleep(2000);

        dbContacts.child("Test").get().addOnSuccessListener(dataSnapshot -> {
            Map<String, Object> data = (Map<String, Object>) dataSnapshot.getValue();
            assertEquals(contact_name, data.get("name"));
            assertEquals(contact_phone, data.get("phoneNumber"));
        });

    }
}
