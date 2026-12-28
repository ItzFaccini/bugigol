package com.itzfaccini.housefc;

import android.content.Context;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.wifi.WifiManager;
import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.IOException;
import java.net.DatagramSocket;
import java.net.Inet4Address;
import java.net.InetAddress;
import java.net.InterfaceAddress;
import java.net.NetworkInterface;
import java.net.Socket;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Partida pela mesma rede Wi-Fi: dá ao jogo (docs/lan.js) o que o Fio faz. */
@CapacitorPlugin(name = "Lan")
public class Lan extends Plugin {

    private final ExecutorService fila = Executors.newCachedThreadPool();
    private WifiManager.MulticastLock trava;

    private final Fio fio = new Fio(
        new Fio.Ouvinte() {
            @Override
            public void linha(int de, String texto) {
                notifyListeners("linha", new JSObject().put("de", de).put("t", texto));
            }

            @Override
            public void caiu(int de) {
                notifyListeners("caiu", new JSObject().put("de", de));
            }
        }
    );

    private Network wifi() {
        ConnectivityManager c = (ConnectivityManager) getContext().getSystemService(Context.CONNECTIVITY_SERVICE);
        for (Network n : c.getAllNetworks()) {
            NetworkCapabilities q = c.getNetworkCapabilities(n);
            if (q != null && q.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) && !q.hasTransport(NetworkCapabilities.TRANSPORT_VPN)) return n;
        }
        return null;
    }

    private Fio.Preparo preparo(Network n) {
        return new Fio.Preparo() {
            @Override
            public void socket(Socket s) throws IOException {
                if (n != null) n.bindSocket(s);
            }

            @Override
            public void datagrama(DatagramSocket s) throws IOException {
                if (n != null) n.bindSocket(s);
            }
        };
    }

    /** Endereços deste celular em redes locais, Wi-Fi ou ponto de acesso; dados móveis e VPN ficam de fora. */
    private static List<InterfaceAddress> locais() {
        List<InterfaceAddress> l = new ArrayList<>();
        try {
            for (NetworkInterface i : Collections.list(NetworkInterface.getNetworkInterfaces())) {
                String nome = i.getName();
                if (!i.isUp() || i.isLoopback() || i.isPointToPoint() || nome.matches(".*(rmnet|ccmni|pdp|tun|ppp|clat|dummy).*")) continue;
                for (InterfaceAddress a : i.getInterfaceAddresses()) {
                    if (!(a.getAddress() instanceof Inet4Address) || !a.getAddress().isSiteLocalAddress()) continue;
                    if (nome.startsWith("wlan")) l.add(0, a);
                    else l.add(a);
                }
            }
        } catch (IOException e) {
            // sem rede
        }
        return l;
    }

    private void acorda(boolean sim) { // sem esta trava, muitos celulares ignoram as perguntas da rede para poupar bateria
        if (trava == null) {
            trava = ((WifiManager) getContext().getApplicationContext().getSystemService(Context.WIFI_SERVICE)).createMulticastLock("house-fc");
            trava.setReferenceCounted(false);
        }
        if (sim) trava.acquire();
        else if (trava.isHeld()) trava.release();
    }

    @PluginMethod
    public void enderecos(PluginCall call) {
        fila.execute(() -> {
            JSArray l = new JSArray();
            for (InterfaceAddress a : locais()) l.put(a.getAddress().getHostAddress());
            call.resolve(new JSObject().put("l", l));
        });
    }

    @PluginMethod
    public void abrir(PluginCall call) {
        fila.execute(() -> {
            try {
                fio.abrir(call.getString("cartaz", ""));
                acorda(true);
                call.resolve();
            } catch (Exception e) {
                call.reject("abrir", e);
            }
        });
    }

    @PluginMethod
    public void procurar(PluginCall call) {
        fila.execute(() -> {
            List<InetAddress> alvos = new ArrayList<>();
            for (InterfaceAddress a : locais()) if (a.getBroadcast() != null) alvos.add(a.getBroadcast());
            JSArray l = new JSArray();
            Map<String, String> m = Fio.procurar(alvos, preparo(wifi()), call.getInt("ms", 1200));
            for (Map.Entry<String, String> e : m.entrySet()) l.put(new JSObject().put("ip", e.getKey()).put("cartaz", e.getValue()));
            call.resolve(new JSObject().put("l", l));
        });
    }

    @PluginMethod
    public void chamar(PluginCall call) {
        fila.execute(() -> {
            String ip = call.getString("ip", "");
            if (!ip.matches("\\d{1,3}(\\.\\d{1,3}){3}")) {
                call.reject("ip");
                return;
            }
            Network n = wifi();
            try {
                int id;
                try {
                    id = fio.chamar(ip, preparo(n), 3000);
                } catch (IOException e) {
                    if (n == null) throw e;
                    id = fio.chamar(ip, null, 3000); // quem está com o ponto de acesso ligado fala com o outro por fora do Wi-Fi
                }
                call.resolve(new JSObject().put("de", id));
            } catch (Exception e) {
                call.reject("chamar", e);
            }
        });
    }

    @PluginMethod
    public void mandar(PluginCall call) {
        fio.mandar(call.getInt("para", 0), call.getString("t", ""));
        call.resolve();
    }

    @PluginMethod
    public void desligar(PluginCall call) {
        fio.desligar(call.getInt("para", 0));
        call.resolve();
    }

    @PluginMethod
    public void fechar(PluginCall call) {
        fila.execute(() -> {
            fio.fechar();
            acorda(false);
            call.resolve();
        });
    }

    @Override
    protected void handleOnDestroy() {
        fio.fechar();
        acorda(false);
    }
}
