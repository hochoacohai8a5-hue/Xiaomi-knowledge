package android.graphics;
/** Desktop test double only. Never bundle with Android code. */
public class Matrix {
    public float sx,sy,px,py;
    public Matrix() {}
    public Matrix(Matrix src) {}
    public void setScale(float x, float y, float cx, float cy) {
        sx=x; sy=y; px=cx; py=cy;
    }
}
