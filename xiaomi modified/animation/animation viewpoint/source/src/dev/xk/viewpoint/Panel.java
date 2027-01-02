package dev.xk.viewpoint;

import android.app.Activity;
import android.content.*;
import android.content.res.ColorStateList;
import android.graphics.*;
import android.graphics.drawable.GradientDrawable;
import android.os.*;
import android.view.*;
import android.widget.*;
import java.util.Locale;

/** The unprivileged settings app has no Xposed dependencies. */
public final class Panel extends Activity {
    static final int BG=0xff101822, CARD=0xff1e2b39, MUTED=0xffaec2d2, INK=0xfff5f9fc,
            AQUA=0xff73e2cc, DARK=0xff10352f;
    private LinearLayout root,editor;
    private TextView status,info,apply,stockChip;
    private final TextView[] chips=new TextView[4],values=new TextView[4];
    private final SeekBar[] bars=new SeekBar[4];
    private final int[] lows={700,0,0,50}, highs={1500,100,100,300}, initial={1150,50,50,100};
    private final String[] labels={"Scale đầu","Tâm ngang X","Tâm dọc Y","Số mũ đường cong"};
    private final String[] names={"Stock","RN11S 4G","Mi 9","Custom"};
    private int selected=0, generation;
    private boolean changed,loading,pending;
    private Stock.Range rom;
    private Sample preview;
    private SharedPreferences memory;
    private int dp(float v) { return Math.round(v*getResources().getDisplayMetrics().density); }
    private GradientDrawable fill(int color,int radius) {
        GradientDrawable d=new GradientDrawable(); d.setColor(color); d.setCornerRadius(dp(radius)); return d;
    }
    private LinearLayout group(boolean row) {
        LinearLayout g=new LinearLayout(this);
        g.setOrientation(row?LinearLayout.HORIZONTAL:LinearLayout.VERTICAL);
        if (row) g.setGravity(Gravity.CENTER_VERTICAL);
        return g;
    }
    private void add(LinearLayout g, View v,int top) {
        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,-2);
        p.topMargin=dp(top); g.addView(v,p);
    }
    private TextView label(String s,int size,int color,boolean bold) {
        TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setTextColor(color);
        t.setTypeface(Typeface.create("sans-serif",bold?Typeface.BOLD:Typeface.NORMAL));
        t.setIncludeFontPadding(false);t.setLineSpacing(dp(2),1);return t;
    }
    private TextView button(String text) {
        TextView t=label(text,15,INK,true); t.setGravity(Gravity.CENTER);
        t.setMinHeight(dp(48)); t.setPadding(dp(8),dp(10),dp(8),dp(10));t.setFocusable(true);
        t.setBackground(fill(CARD,14)); t.setClickable(true);return t;
    }
    private void pair(LinearLayout row,View a,View b) {
        row.addView(a,new LinearLayout.LayoutParams(0,-2,1));
        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(0,-2,1);
        p.leftMargin=dp(10);row.addView(b,p);
    }
    private String num(int i) {
        int n=bars[i].getProgress()+lows[i];
        if(i==0)return String.format(Locale.ROOT,"%.1f",n/10f);
        if(i==3)return String.format(Locale.ROOT,"%.2f",n/100f);
        return String.valueOf(n);
    }
    private String command() {
        if (selected!=3) return Profile.values()[selected].id;
        return "custom:"+num(0)+":"+num(1)+":"+num(2)+":"+num(3);
    }
    private void paintState() {
        for(int i=0;i<4;i++) {
            chips[i].setBackground(fill(i==selected?AQUA:CARD,14));
            chips[i].setTextColor(i==selected?DARK:INK);
            chips[i].setSelected(i==selected);
            values[i].setText(num(i)+(i==3?"":"%"));
            bars[i].setContentDescription(labels[i]+" "+values[i].getText());
        }
        editor.setVisibility(selected==3?View.VISIBLE:View.GONE);
        Profile.Selection s=rom==null?null:Profile.parse(command(),rom);
        if (s!=null) {
            stockChip.setText("Stock · "+percent(rom.start));
            info.setText(percent(s.start)+"  →  100%     ·     "+(s.start==1f?"Giữ kích thước":s.start>1f?"Thu nhỏ":"Phóng to"));
        } else {
            stockChip.setText("Stock");
            info.setText("Chưa đọc được scale gốc của SystemUI");
        }
        preview.show(s);
        apply.setEnabled(!pending && s!=null);apply.setAlpha(apply.isEnabled()?1f:.45f);
        apply.setText(pending?"Đang xác nhận…":"Áp dụng "+names[selected]);
    }
    private static String percent(float v) {
        String t=String.format(Locale.ROOT,"%.3f",100*v);
        return t.replaceFirst("\\.?0+$","")+"%";
    }
    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        memory=getSharedPreferences("panel",MODE_PRIVATE);
        ScrollView scroll=new ScrollView(this); scroll.setBackgroundColor(BG); scroll.setFillViewport(true);
        scroll.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener(){
            @Override public WindowInsets onApplyWindowInsets(View v,WindowInsets in){
                Insets i=in.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());
                v.setPadding(i.left,i.top,i.right,i.bottom);return in;
            }
        });
        root=group(false); root.setPadding(dp(20),dp(20),dp(20),dp(28));scroll.addView(root);
        LinearLayout head=group(true);
        TextView mark=label("TAPAS   /   GLOBAL 208",11,AQUA,true);
        mark.setLetterSpacing(.08f);
        head.addView(mark,new LinearLayout.LayoutParams(0,-2,1));
        head.addView(label("v0.2.0",12,MUTED,true));add(root,head,0);
        add(root,label("Viewpoint",32,INK,true),5);
        status=label("Đang đọc SystemUI…",14,MUTED,false);add(root,status,6);
        preview=new Sample();preview.setBackground(fill(CARD,20));
        LinearLayout.LayoutParams fp=new LinearLayout.LayoutParams(-1,dp(132));fp.topMargin=dp(18);root.addView(preview,fp);
        info=label("",15,INK,true);add(root,info,12);
        add(root,label("Mô phỏng hình học  ·  Chạm hình để xem lại",12,MUTED,false),5);
        for (int n=0;n<4;n++) {
            final int index=n;
            chips[n]=button(names[n]);chips[n].setOnClickListener(new View.OnClickListener(){
                @Override public void onClick(View v){selected=index;changed=true;paintState();preview.play();}
            });
        }
        stockChip=chips[0];
        for(int i=0;i<4;i+=2){LinearLayout row=group(true);pair(row,chips[i],chips[i+1]);add(root,row,i==0?18:10);}
        editor=group(false);editor.setBackground(fill(CARD,18));editor.setPadding(dp(14),dp(4),dp(14),dp(14));
        for(int n=0;n<4;n++){
            final int i=n;
            LinearLayout row=group(true);TextView title=label(labels[i],14,INK,false);
            values[i]=label("",15,AQUA,true);values[i].setGravity(Gravity.END);
            row.addView(title,new LinearLayout.LayoutParams(0,-2,1));row.addView(values[i]);add(editor,row,12);
            SeekBar bar=bars[i]=new SeekBar(this);bar.setMax(highs[i]-lows[i]);
            bar.setProgress(memory.getInt("v"+i,initial[i])-lows[i]);bar.setMinimumHeight(dp(44));
            bar.setThumbTintList(ColorStateList.valueOf(AQUA));bar.setProgressTintList(ColorStateList.valueOf(AQUA));
            bar.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){
                @Override public void onProgressChanged(SeekBar b,int v,boolean user){
                    if (user && !loading){changed=true;paintState();}
                }
                @Override public void onStartTrackingTouch(SeekBar b){}
                @Override public void onStopTrackingTouch(SeekBar b){preview.play();}
            });
            add(editor,bar,0);
        }
        add(editor,label("Tâm 50/50 ở giữa. Số mũ lớn hơn 1 đưa scale về 100% sớm hơn trong cùng nhịp ROM.",13,MUTED,false),2);
        TextView reset=button("Đặt lại thông số");reset.setTextColor(AQUA);
        reset.setOnClickListener(new View.OnClickListener(){
            @Override public void onClick(View v){
                for(int i=0;i<4;i++)bars[i].setProgress(initial[i]-lows[i]);
                changed=true;paintState();preview.play();
            }
        });add(editor,reset,4);add(root,editor,12);
        apply=button("");apply.setBackground(fill(AQUA,15));apply.setTextColor(DARK);
        apply.setOnClickListener(new View.OnClickListener(){
            @Override public void onClick(View v){send(command()+":"+SystemClock.elapsedRealtimeNanos());}
        });add(root,apply,16);
        TextView refresh=button("Đọc lại từ SystemUI");
        refresh.setOnClickListener(new View.OnClickListener(){
            @Override public void onClick(View v){changed=false;send("query");}
        });add(root,refresh,10);
        add(root,label("Có hiệu lực từ lần mở khóa về app toàn màn hình tiếp theo. Home dùng animation riêng.",13,MUTED,false),14);
        setContentView(scroll);paintState();
    }
    @Override protected void onResume(){super.onResume();if(!pending)send("query");}
    private void fail(){
        pending=false;rom=null;
        status.setText("Chưa có xác nhận. Kiểm tra scope, reboot lần đầu hoặc dùng vp.sh status.");
        paintState();
    }
    private void send(final String cmd){
        final int ticket=++generation;
        pending=true;paintState();
        Intent i=new Intent(Profile.ACTION).setPackage("com.android.systemui").putExtra("command",cmd);
        i.addFlags(Intent.FLAG_RECEIVER_FOREGROUND);
        try {
            sendOrderedBroadcast(i,null,new BroadcastReceiver(){
                @Override public void onReceive(Context c,Intent ignored){
                    if (ticket!=generation || isDestroyed())return;
                    String answer=getResultData();
                    if(getResultCode()!=RESULT_OK || answer==null){fail();return;}
                    try {
                        String[] a=answer.split("\\|",-1);
                        float start=Float.parseFloat(a[0]);
                        if(a.length!=3 || !(start>0 && start<1)) {fail();return;}
                        rom=new Stock.Range(start,1f-start);
                        Profile.Selection s=Profile.parse("default".equals(a[1])?"stock":a[1],rom);
                        boolean query=cmd.equals("query");
                        if(s==null || (!query && !cmd.equals(a[1]))) {fail();return;}
                        if(!query || !changed) {
                            selected=s.profile.ordinal(); changed=false;
                            if(selected==3) {
                                loading=true;
                                int[] vals={Math.round(s.start*1000),Math.round(s.pivotX),Math.round(s.pivotY),Math.round(s.power*100)};
                                SharedPreferences.Editor e=memory.edit();
                                for(int j=0;j<4;j++){bars[j].setProgress(vals[j]-lows[j]);e.putInt("v"+j,vals[j]);}
                                e.apply();loading=false;
                            }
                        }
                        pending=false;status.setText("Đang dùng "+names[s.profile.ordinal()]+"  ·  "+percent(s.start)+"  ·  PID "+a[2]);
                        paintState();
                    } catch(RuntimeException e){fail();}
                }
            },null,RESULT_CANCELED,null,null);
        } catch(RuntimeException e){fail();}
    }
    /** Geometry-only preview with the same remap; time axis deliberately separate from Folme. */
    private final class Sample extends View {
        final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
        Profile.Selection choice;
        long started;
        Sample(){super(Panel.this);setContentDescription("Xem thử chuyển động");setOnClickListener(new OnClickListener(){
            @Override public void onClick(View v){play();}
        });}
        void show(Profile.Selection s){choice=s;started=0;invalidate();}
        void play(){started=SystemClock.uptimeMillis();invalidate();}
        void box(Canvas c,float x,float y,float w,float h,float r,int color){
            p.setColor(color);c.drawRoundRect(x,y,x+w,y+h,r,r,p);
        }
        @Override protected void onDraw(Canvas c) {
            float unit=Math.min(getWidth()/320f,getHeight()/132f);
            c.save();c.translate(getWidth()/2f,getHeight()/2f);c.scale(unit,unit);
            float x=-66,y=-38,w=132,h=76;
            float px=x+w*(choice==null?.5f:choice.pivotX/100f),py=y+h*(choice==null?.5f:choice.pivotY/100f);
            p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(1.4f);
            box(c,x-1,y-1,w+2,h+2,9,0xff69879e);p.setStyle(Paint.Style.FILL);
            if(choice!=null) {
                float t=started==0?0:Math.min(1,(SystemClock.uptimeMillis()-started)/680f);
                float s=choice.remap(choice.rom.start+t*choice.rom.delta);
                c.scale(s,s,px,py);
                if(started!=0 && t<1)postInvalidateOnAnimation();
            }
            box(c,x,y,w,h,8,0xffdfe9f1);
            box(c,x+9,y+9,22,13,4,0xff318878);box(c,x+37,y+12,64,6,3,0xff456074);
            for(int i=0;i<3;i++)box(c,x+9,y+31+13*i,w-18-i*10,7,3,0xffaabecd);
            p.setColor(DARK);c.drawCircle(px,py,5,p);p.setColor(AQUA);c.drawCircle(px,py,3,p);c.restore();
        }
    }
}
