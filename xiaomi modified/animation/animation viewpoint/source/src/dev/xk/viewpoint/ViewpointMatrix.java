package dev.xk.viewpoint;

import android.graphics.Matrix;
import android.util.Log;

public final class ViewpointMatrix extends Matrix {
    private final Profile.Selection selection;
    private boolean traced;
    public ViewpointMatrix(Matrix original, Profile.Selection state) {
        super(original);
        selection = state;
    }
    @Override public void setScale(float sx, float sy, float px, float py) {
        if (sx != sy || selection == null || !selection.matches(sx) || selection.profile==Profile.STOCK) {
            super.setScale(sx, sy, px, py);
            return;
        }
        float out = selection.remap(sx);
        // ROM passes half of the actual target width and height, not screen dimensions.
        if (selection.profile==Profile.CUSTOM) {
            px *= selection.pivotX/50f;
            py *= selection.pivotY/50f;
        }
        super.setScale(out, out, px, py);
        if (!traced && sx!=1f) {
            traced = true;
            Log.i("XKViewpoint2", "SCALE value=" + selection.value + " in=" + sx + " out=" + out
                 + " px=" + px + " py=" + py);
        }
    }
}
