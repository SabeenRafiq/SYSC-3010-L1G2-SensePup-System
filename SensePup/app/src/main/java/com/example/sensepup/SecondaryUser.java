package com.example.sensepup;

import android.graphics.Color;
import android.os.Bundle;
import android.view.View;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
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

import org.w3c.dom.Text;

public class SecondaryUser extends AppCompatActivity {

    //Connect to firebase
    //Referenced from https://firebase.google.com/docs/database/android/start?_gl=1*n1dkqf*_up*MQ..*_ga*NjU3MjQxNDkwLjE3Njk5ODY5MzY.*_ga_CW55HF8NVT*czE3Njk5ODY5MzYkbzEkZzAkdDE3Njk5ODY5MzYkajYwJGwwJGgw#java
    FirebaseDatabase database = FirebaseDatabase.getInstance();
    DatabaseReference dbStartPause = database.getReference("StartPause");
    DatabaseReference dbHelp = database.getReference("HelpRequested");
    DatabaseReference dbIP = database.getReference("IPAddress");

    
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
        setContentView(R.layout.activity_secondary_user);

        //help listener
        TextView help_requested = (TextView) findViewById(R.id.help_requested_message);
        TextView help_gps = (TextView) findViewById(R.id.help_gps_message);

        dbHelp.addValueEventListener(new ValueEventListener() {
            @Override
            public void onDataChange(DataSnapshot snapshot){

                if (snapshot.exists()) {
                    Boolean isRequested = snapshot.child("isRequested").getValue(Boolean.class);

                    if (Boolean.TRUE.equals(isRequested)) {
                        String help_msg = "Help Requested at: ";
                        String gps_cood = snapshot.child("lat").getValue(Double.class) + ", " + snapshot.child("long").getValue(Double.class);
                        help_requested.setText(help_msg);
                        help_gps.setText(gps_cood);
                        help_requested.setTextColor(Color.parseColor("#FF3E3E"));
                        help_gps.setTextColor(Color.parseColor("#FF3E3E"));
                    }
                    else {
                        String help_msg = "Help NOT Requested";
                        help_requested.setText(help_msg);
                        help_gps.setText("");
                        help_requested.setTextColor(Color.parseColor("#000000"));
                        help_gps.setTextColor(Color.parseColor("#000000"));
                    }
                }
            }
            @Override
            public void onCancelled(@NonNull DatabaseError error) {
                Toast.makeText(SecondaryUser.this, "Error: Unable to Connect to Database", Toast.LENGTH_SHORT).show();
            }
        });



        //Display live camera view
        //Display live location data from gps sensor
        //Display help requested message

        //Livestream
        //Referenced from: https://developer.android.com/develop/ui/views/layout/webapps/webview
        WebView livestream = (WebView) findViewById(R.id.livestream);
        livestream.setInitialScale(160);



        dbIP.child("address").addValueEventListener(new ValueEventListener() {
            @Override
            public void onDataChange(@NonNull DataSnapshot snapshot) {
                if(snapshot.exists()){
                    String ipAddress = snapshot.getValue(String.class);
                    if (ipAddress != null && !ipAddress.equals("null")) {
                        String url = "http://"+ipAddress+":8000/index.html";
                        livestream.loadUrl(url);
                        //Toast.makeText(SecondaryUser.this, "IP Address: " + ipAddress, Toast.LENGTH_SHORT).show();
                    }
                }
            }
            @Override
            public void onCancelled(@NonNull DatabaseError error) {
                Toast.makeText(SecondaryUser.this, "Error: Unable to Connect to Database", Toast.LENGTH_SHORT).show();

            }
        });

        //Refresh Button
        Button refresh = (Button) findViewById(R.id.refresh_button);
        refresh.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                livestream.reload();
                Toast.makeText(SecondaryUser.this, "Refreshed", Toast.LENGTH_SHORT).show();

                //Referenced from: https://developer.android.com/reference/android/webkit/WebViewClient
                //If not able to load website:
                //livestream.setWebViewClient(new WebViewClient() {
                //    public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                //        Toast.makeText(SecondaryUser.this, "Error: SensePup Not Active", Toast.LENGTH_SHORT).show();
                //   }
                //});
            }
        });

        TextView sensepup_status = (TextView) findViewById(R.id.sensepup_status);
        dbStartPause.child("value").addValueEventListener(new ValueEventListener() {
            @Override
            public void onDataChange(@NonNull DataSnapshot snapshot) {
                if(snapshot.exists()){
                    livestream.reload();
                    //Toast.makeText(SecondaryUser.this, "Refreshed", Toast.LENGTH_SHORT).show();
                }
                if(snapshot.getValue(String.class).equals("start")){
                    String msg_start = "SensePup Status: Started";
                    sensepup_status.setText(msg_start);
                    sensepup_status.setTextColor(Color.parseColor("#92ed78"));
                }
                else{
                    String msg_pause = "SensePup Status: Paused";
                    sensepup_status.setText(msg_pause);
                    sensepup_status.setTextColor(Color.parseColor("#4887F8"));
                }
            }
            @Override
            public void onCancelled(@NonNull DatabaseError error) {
                Toast.makeText(SecondaryUser.this, "Error: Unable to Connect to Database", Toast.LENGTH_SHORT).show();

            }
        });
    }
}