package com.example.sensepup.unitest;

//import static androidx.test.espresso.Espresso;
import static androidx.test.espresso.Espresso.onView;
import static androidx.test.espresso.action.ViewActions.click;
import static androidx.test.espresso.action.ViewActions.closeSoftKeyboard;
import static androidx.test.espresso.action.ViewActions.typeText;
import static androidx.test.espresso.assertion.ViewAssertions.matches;
import static androidx.test.espresso.matcher.ViewMatchers.withId;
import static androidx.test.espresso.matcher.ViewMatchers.withText;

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
 * When contact entered in edit contacts page, does it show up on table view
 * Referenced from: https://developer.android.com/training/testing/espresso
 */
@RunWith(AndroidJUnit4.class)
public class Test15EditContactsTable {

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
    public void testEditContactsTable() throws InterruptedException {
        SystemClock.sleep(1500);

        //First go to edit contacts layout
        onView(ViewMatchers.withId(R.id.edit_contacts_button)).perform(click());
        SystemClock.sleep(1500);

        //reset contacts
        onView(withId(R.id.button_clear)).perform(click());
        SystemClock.sleep(1500);

        //Then enter sample name and contact info
        //Needed to add closeSoftKeyboard() otherwise it would just be stuck on first field
        //Referenced ^ from https://docs.getxray.app/space/XRAYCLOUD/44564957/Testing+Android+apps+using+Espresso+in+Java+or+Kotlin
        onView(withId(R.id.name_input)).perform(typeText("sample"),  closeSoftKeyboard());
        onView(withId(R.id.phone_number_input)).perform(typeText("+01234567890"),  closeSoftKeyboard());
        SystemClock.sleep(1500);

        //Then press save contact info button
        onView(withId(R.id.button_save_info)).perform(click());
        SystemClock.sleep(1500);

        //then check if table view is updated
        onView(withId(R.id.name1)).check(matches(withText("sample")));
        onView(withId(R.id.number1)).check(matches(withText("+01234567890")));
        SystemClock.sleep(1500);

    }

    @After
    public void tearDown() throws Exception {
        FirebaseDatabase database = FirebaseDatabase.getInstance();
        DatabaseReference dbAppActivity = database.getReference("AppActivity");
        dbAppActivity.removeValue();
    }

}
