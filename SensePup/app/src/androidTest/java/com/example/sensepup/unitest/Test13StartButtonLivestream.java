package com.example.sensepup.unitest;

//import static androidx.test.espresso.Espresso;
import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.Espresso.pressBack;
import static androidx.test.espresso.action.ViewActions.click;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.matcher.ViewMatchers.isDisplayed;
import static androidx.test.espresso.matcher.ViewMatchers.withId;
import static androidx.test.espresso.web.assertion.WebViewAssertions.webMatches;
import static androidx.test.espresso.web.model.Atoms.getTitle;
import static androidx.test.espresso.web.sugar.Web.onWebView;

import static org.hamcrest.CoreMatchers.containsString;

import android.os.SystemClock;

import androidx.test.espresso.matcher.ViewMatchers;
import androidx.test.ext.junit.rules.ActivityScenarioRule;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.rule.GrantPermissionRule;

import com.example.sensepup.MainActivity;
import com.example.sensepup.R;
import com.google.firebase.database.DatabaseReference;
import com.google.firebase.database.FirebaseDatabase;

import org.junit.After;
import org.junit.Before;
import org.junit.Rule;
import org.junit.Test;
import org.junit.runner.RunWith;


/**
 * When start button pressed by primary user, does livestreaming start for secondary user
 * Referenced from: https://developer.android.com/training/testing/espresso
 */
@RunWith(AndroidJUnit4.class)
public class Test13StartButtonLivestream {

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

    //Test if start button starts livestreaming
    @Test
    public void testStartButtonLivestream() throws InterruptedException {
        SystemClock.sleep(1500);

        //First go to primary user layout by pressing primary user button
        onView(ViewMatchers.withId(R.id.primary_user_button)).perform(click());
        SystemClock.sleep(1500);

        //Then press start button
        onView(withId(R.id.start_pause_button)).perform(click());
        SystemClock.sleep(1500);

        //Then go back to home page
        pressBack();
        SystemClock.sleep(1500);

        //Then press secondary user button
        onView(withId(R.id.secondary_user_button)).perform(click());
        SystemClock.sleep(1500);

        //Then see if livestream has begun
        onView(withId(R.id.livestream)).check(matches(isDisplayed()));

        //See if link is loaded
        //Referenced https://developer.android.com/training/testing/espresso/web#kts
        SystemClock.sleep(1500);
        onWebView(withId(R.id.livestream)).forceJavascriptEnabled();
        onWebView(withId(R.id.livestream)).check(webMatches(getTitle(), containsString("SensePup Livestream")));;

        SystemClock.sleep(1500);

    }

    @After
    public void tearDown() throws Exception {
        FirebaseDatabase database = FirebaseDatabase.getInstance();
        DatabaseReference dbAppActivity = database.getReference("AppActivity");
        dbAppActivity.removeValue();
    }
}
