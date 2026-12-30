package com.itzfaccini.housefc;

import android.content.ContentResolver;
import android.content.ContentValues;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.MediaStore;
import android.util.Base64;
import androidx.core.content.FileProvider;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.google.android.gms.games.PlayGames;
import com.google.android.gms.games.PlayGamesSdk;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;

/** O que o jogo pede ao Android: guardar o vídeo na galeria e compartilhar. Quem chama é docs/app.js. */
@CapacitorPlugin(name = "Casa")
public class Casa extends Plugin {

    private File pasta() {
        File p = new File(getContext().getCacheDir(), "video");
        p.mkdirs();
        return p;
    }

    private File bruto() {
        return new File(pasta(), "montando.tmp");
    }

    private static String limpo(String nome) { // só letras, números, ponto e traço
        String n = nome == null ? "" : nome.replaceAll("[^A-Za-z0-9.-]", "");
        return n.endsWith(".mp4") ? n : "bugigol.mp4";
    }

    private static void copia(File de, OutputStream para) throws IOException {
        try (InputStream e = new FileInputStream(de)) {
            byte[] b = new byte[65536];
            int n;
            while ((n = e.read(b)) > 0) para.write(b, 0, n);
        }
    }

    private static JSObject corte = new JSObject();

    /** O espaço da câmera do celular, em cada lado, para o jogo desenhar até a borda sem esconder botões. */
    void avisaCorte(int esquerda, int direita) {
        JSObject q = new JSObject();
        q.put("l", esquerda);
        q.put("r", direita);
        corte = q;
        notifyListeners("corte", q);
    }

    /** O nome do perfil do Play Games, para aparecer embaixo do placar. Vazio se a pessoa não tem perfil ou não entrou: o jogo usa o apelido. */
    @PluginMethod
    public void perfil(PluginCall call) {
        if (getContext().getString(R.string.game_services_project_id).isEmpty()) {
            nome(call, "");
            return;
        }
        getActivity().runOnUiThread(() -> {
            try {
                PlayGamesSdk.initialize(getContext());
                PlayGames.getGamesSignInClient(getActivity()).isAuthenticated().addOnCompleteListener(t -> {
                    if (!t.isSuccessful() || !t.getResult().isAuthenticated()) {
                        nome(call, "");
                        return;
                    }
                    PlayGames.getPlayersClient(getActivity()).getCurrentPlayer().addOnCompleteListener(p -> nome(call, p.isSuccessful() && p.getResult() != null ? p.getResult().getDisplayName() : ""));
                });
            } catch (RuntimeException e) {
                nome(call, "");
            }
        });
    }

    private static void nome(PluginCall call, String n) {
        JSObject q = new JSObject();
        q.put("nome", n);
        call.resolve(q);
    }

    @PluginMethod
    public void corte(PluginCall call) {
        call.resolve(corte);
    }

    @PluginMethod
    public void parte(PluginCall call) {
        try (FileOutputStream s = new FileOutputStream(bruto(), !Boolean.TRUE.equals(call.getBoolean("novo", false)))) {
            s.write(Base64.decode(call.getString("dados", ""), Base64.DEFAULT));
            call.resolve();
        } catch (Exception e) {
            call.reject("parte", e);
        }
    }

    @PluginMethod
    public void salvarVideo(PluginCall call) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q) { // Android 9 ou mais velho: quem guarda é o app escolhido
            compartilharVideo(call);
            return;
        }
        ContentResolver r = getContext().getContentResolver();
        ContentValues v = new ContentValues();
        v.put(MediaStore.Video.Media.DISPLAY_NAME, limpo(call.getString("nome")));
        v.put(MediaStore.Video.Media.MIME_TYPE, "video/mp4");
        v.put(MediaStore.Video.Media.RELATIVE_PATH, Environment.DIRECTORY_MOVIES + "/Bugigol");
        v.put(MediaStore.Video.Media.IS_PENDING, 1);
        Uri u = r.insert(MediaStore.Video.Media.getContentUri(MediaStore.VOLUME_EXTERNAL_PRIMARY), v);
        if (u == null) {
            call.reject("galeria");
            return;
        }
        try {
            try (OutputStream s = r.openOutputStream(u)) {
                if (s == null) throw new IOException("galeria");
                copia(bruto(), s);
            }
            ContentValues pronto = new ContentValues();
            pronto.put(MediaStore.Video.Media.IS_PENDING, 0);
            r.update(u, pronto, null, null);
            call.resolve();
        } catch (Exception e) {
            r.delete(u, null, null);
            call.reject("galeria", e);
        }
    }

    @PluginMethod
    public void compartilharVideo(PluginCall call) {
        try {
            File f = new File(pasta(), limpo(call.getString("nome")));
            try (OutputStream s = new FileOutputStream(f)) {
                copia(bruto(), s);
            }
            Uri u = FileProvider.getUriForFile(getContext(), getContext().getPackageName() + ".fileprovider", f);
            Intent i = new Intent(Intent.ACTION_SEND).setType("video/mp4").putExtra(Intent.EXTRA_STREAM, u).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            i.setClipData(android.content.ClipData.newRawUri("Bugigol", u));
            getActivity().startActivity(Intent.createChooser(i, "Mandar o vídeo"));
            call.resolve();
        } catch (Exception e) {
            call.reject("compartilhar", e);
        }
    }

    @PluginMethod
    public void compartilharTexto(PluginCall call) {
        Intent i = new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, call.getString("texto", ""));
        getActivity().startActivity(Intent.createChooser(i, "Convidar para o jogo"));
        call.resolve();
    }
}
