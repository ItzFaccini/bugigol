# Tira do pacote o código que o jogo não usa. Os nomes ficam como são: os erros continuam legíveis e nada que é achado pelo nome se perde.
-dontobfuscate
-keepattributes *Annotation*,Signature,InnerClasses,EnclosingMethod,JavascriptInterface
# O que é nosso e o Capacitor chama pelo nome
-keep class com.itzfaccini.housefc.** { *; }
-keep class com.getcapacitor.** { *; }
-keep class com.capacitorjs.** { *; }
-keep class org.apache.cordova.** { *; }
-keepclassmembers class * { @android.webkit.JavascriptInterface <methods>; }
-dontwarn com.getcapacitor.**
-dontwarn org.apache.cordova.**
