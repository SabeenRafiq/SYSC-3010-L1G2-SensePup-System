package com.example.sensepup.unitest;

//import static androidx.test.espresso.Espresso;
import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.Espresso.pressBack;
import static androidx.test.espresso.action.ViewActions.click;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.matcher.ViewMatchers.withId;
import static androidx.test.espresso.matcher.ViewMatchers.withText;

import static org.junit.Assert.assertEquals;

import android.location.Location;
import android.os.SystemClock;

import androidx.test.ext.junit.rules.ActivityScenarioRule;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.rule.GrantPermissionRule;

import com.example.sensepup.MainActivity;
import com.example.sensepup.R;
import com.google.android.gms.location.FusedLocationProviderClient;
import com.google.android.gms.location.LocationServices;
import com.google.android.gms.tasks.OnSuccessListener;
import com.google.firebase.database.DatabaseReference;
import com.google.firebase.database.FirebaseDatabase;

import org.junit.After;
import org.junit.Before;
import org.junit.Rule;
import org.junit.Test;
import org.junit.runner.RunWith;

import java.util.concurrent.ExecutionException;
import java.util.concurrent.atomic.AtomicReference;


/**
 * When help button pressed by primary user, does message with gps show for secondary user
 * Referenced from: https://developer.android.com/training/testing/espresso
 */
@RunWith(AndroidJUnit4.class)
public class Test14HelpCheckGPSPhone {

    //Grant GPS location (referenced from https://alexzh.com/ui-testing-of-android-runtime-permissions/)
    @Rule
    public GrantPermissionRule allowPermission = GrantPermissionRule.grant(android.Manifest.permission.ACCESS_FINE_LOCATION);

    //Setup main activity
    @Rule
    public ActivityScenarioRule<MainActivity> activityRule =  new ActivityScenarioRule<>(MainActivity.class);

    @Before
    public void setup() throws Exception {
        FirebaseDatabase database = FirebaseDatabase.getInstance();
        DatabaseReference dbAppActivity = database.getReference("AppActivity");
        dbAppActivity.removeValue();
    }

    //Test if help button shows message on secondary user page with correct gps location
    @Test
    public void testHelpRequestCheckGPS() throws InterruptedException, ExecutionException {
        SystemClock.sleep(1500);

        //First go to primary user layout by pressing primary user button
        onView(withId(R.id.primary_user_button)).perform(click());
        SystemClock.sleep(1500);

        //Then press start button
        onView(withId(R.id.help_button)).perform(click());
        SystemClock.sleep(1500);

        //Then go back to home page
        pressBack();
        SystemClock.sleep(1500);

        //Then press secondary user button
        onView(withId(R.id.secondary_user_button)).perform(click());
        SystemClock.sleep(1500);

        //Check if message displayed
        onView(withId(R.id.help_requested_message)).check(matches(withText("Help Requested at: ")));
        SystemClock.sleep(1500);

        //Need to use atomic reference to be able to set inside of listener below and use value to check if it matches
        //https://developer.android.com/reference/java/util/concurrent/atomic/AtomicReference
        AtomicReference<String> message = new AtomicReference<>();

        //https://developer.android.com/reference/androidx/test/ext/junit/rules/ActivityScenarioRule
        activityRule.getScenario().onActivity(activity -> {
            FusedLocationProviderClient fusedLocationClient = LocationServices.getFusedLocationProviderClient(activity);

            //Get location
            fusedLocationClient.getLastLocation().addOnSuccessListener(new OnSuccessListener<Location>() {
                @Override
                public void onSuccess(Location location) {
                    Double latitude = location.getLatitude();
                    Double longitude = location.getLongitude();
                    //Set message
                    message.set(latitude + ", " + longitude);
                }
            });
        });

        SystemClock.sleep(1000);

        onView(withId(R.id.help_gps_message)).check(matches(withText(message.get())));
        //See if gps message matches values from firebase


    }

    @After
    public void tearDown() throws Exception {
        FirebaseDatabase database = FirebaseDatabase.getInstance();
        DatabaseReference dbAppActivity = database.getReference("AppActivity");
        dbAppActivity.removeValue();
    }
}
