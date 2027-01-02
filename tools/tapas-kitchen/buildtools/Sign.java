import com.android.apksig.ApkSigner;
import com.android.apksig.ApkVerifier;
import java.io.File;
import java.io.FileInputStream;
import java.security.KeyStore;
import java.security.MessageDigest;
import java.security.PrivateKey;
import java.security.cert.X509Certificate;
import java.util.List;

public final class Sign {
    public static void main(String[] a) throws Exception {
        File out=new File(a[0]);
        if(a.length>1) {
            KeyStore ks=KeyStore.getInstance("PKCS12");
            char[] pass=System.getenv("TAPAS_PASS").toCharArray();
            try(FileInputStream f=new FileInputStream(a[2])){ks.load(f,pass);}
            X509Certificate cert=(X509Certificate)ks.getCertificate("tapas");
            var sc=new ApkSigner.SignerConfig.Builder("tapas",
                    (PrivateKey)ks.getKey("tapas",pass),List.of(cert)).build();
            new ApkSigner.Builder(List.of(sc)).setInputApk(new File(a[1]))
                .setOutputApk(out).setMinSdkVersion(35)
                .setV1SigningEnabled(false).setV2SigningEnabled(true)
                .setV3SigningEnabled(true).setV4SigningEnabled(false)
                .setOtherSignersSignaturesPreserved(false).build().sign();
        }
        var r=new ApkVerifier.Builder(out).setMinCheckedPlatformVersion(35)
                .setMaxCheckedPlatformVersion(35).build().verify();
        System.out.println("Verified on API 35: "+r.isVerified()+" (v3 "+r.isVerifiedUsingV3Scheme()+")");
        if(!r.isVerified()||!r.isVerifiedUsingV3Scheme()) throw new Exception(r.getErrors().toString());
        System.out.println("Certificate SHA-256 "+java.util.HexFormat.of().formatHex(
                MessageDigest.getInstance("SHA-256").digest(r.getSignerCertificates().get(0).getEncoded())));
    }
}
