using System;
using System.IO;
using System.Text;
using System.Drawing;
using System.Reflection;
using System.Collections.Generic;
using System.IO.Compression;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;
using System.Web.Script.Serialization;
using Microsoft.Web.WebView2.WinForms;
using Microsoft.Web.WebView2.Core;

static class Program {
 internal static string Root, Files;
 internal static bool Test;
 [DllImport("user32.dll")] static extern bool SetProcessDpiAwarenessContext(IntPtr value);
 [DllImport("kernel32.dll",CharSet=CharSet.Unicode)] static extern bool SetDllDirectory(string path);
 [STAThread] static void Main(string[] args){
  Test=Array.IndexOf(args,"--verify")>=0;
  Root=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"Nachalat Yahweh",Test?"ForgeTestMuse1207":"World Forge BG");
  Files=Path.Combine(Root,"runtime",typeof(Program).Module.ModuleVersionId.ToString());
  Directory.CreateDirectory(Root);
  try{
   SetProcessDpiAwarenessContext(new IntPtr(-4));
   Application.EnableVisualStyles();
   Application.SetCompatibleTextRenderingDefault(false);
   Directory.CreateDirectory(Files);
   if(!File.Exists(Path.Combine(Files,"complete"))){
    using(var z=new ZipArchive(typeof(Program).Assembly.GetManifestResourceStream("assets"),ZipArchiveMode.Read)){
     foreach(var e in z.Entries){
      var dest=Path.Combine(Files,e.FullName);
      Directory.CreateDirectory(Path.GetDirectoryName(dest));
      e.ExtractToFile(dest,true);
     }
    }
    File.WriteAllText(Path.Combine(Files,"complete"),"1");
   }
   SetDllDirectory(Files);
   AppDomain.CurrentDomain.AssemblyResolve+=(s,e)=>{
    var name=new AssemblyName(e.Name).Name;
    return name=="Microsoft.Web.WebView2.Core"||name=="Microsoft.Web.WebView2.WinForms"?Assembly.LoadFrom(Path.Combine(Files,name+".dll")):null;
   };
   Run();
  } catch(Exception e){Fail(e);}
 }
 [System.Runtime.CompilerServices.MethodImpl(System.Runtime.CompilerServices.MethodImplOptions.NoInlining)]
 static void Run(){Application.Run(new Forge());}
 internal static void Fail(Exception ex){
  File.WriteAllText(Path.Combine(Root,"error.log"),ex.ToString());
  if(!Test)MessageBox.Show(ex.Message+"\n"+Root,"World Forge");
  Environment.ExitCode=1;
 }
}
class Forge:Form {
 const string Origin="https://forge.invalid/";
 WebView2 view=new WebView2();
 string project="Główny",dir,save;
 bool done=false;
 readonly ToolStripComboBox projects=new ToolStripComboBox();
 readonly ToolStripLabel status=new ToolStripLabel("BAR  •  1207 p.n.e.");
 static string FileAt(string s){return Path.Combine(Program.Files,s);}
 static string User(string s){return Path.Combine(Program.Root,s);}
 static JavaScriptSerializer Json(){return new JavaScriptSerializer{MaxJsonLength=80000000};}
 public Forge(){
  Text="Nachalat Yahweh   /   World Forge 4.1 / Genesis 1.0 B-G";
  Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);
  BackColor=Color.FromArgb(31,35,32);
  Size=new Size(1520,900); MinimumSize=new Size(1024,680);
  WindowState=Program.Test?FormWindowState.Normal:FormWindowState.Maximized;
  if(Program.Test)ShowInTaskbar=false;
  view.Dock=DockStyle.Fill;Controls.Add(view);
  var bar=new ToolStrip{GripStyle=ToolStripGripStyle.Hidden,BackColor=BackColor,ForeColor=Color.Wheat,Padding=new Padding(8,3,8,3),RenderMode=ToolStripRenderMode.System};
  bar.Items.Add(new ToolStripLabel("WORLD FORGE     /     "));
  bar.Items.Add(new ToolStripButton("Nowe okno",null,(s,e)=>Process.Start(Application.ExecutablePath,"--window")));
  bar.Items.Add(new ToolStripButton("Folder danych",null,(s,e)=>Process.Start("explorer.exe","\""+Program.Root+"\"")));
  bar.Items.Add(new ToolStripButton("Kopie zapisów",null,(s,e)=>Process.Start("explorer.exe","\""+dir+"\"")));
  status.Alignment=ToolStripItemAlignment.Right;bar.Items.Add(status);
  Controls.Add(bar);
  if(Array.IndexOf(Environment.GetCommandLineArgs(),"--window")>=0)project=Guid.NewGuid().ToString("N").Substring(0,8);
  dir=User("workspaces\\"+project);Directory.CreateDirectory(dir);
  save=Path.Combine(dir,"scenarios.json");
  if(!Program.Test&&project=="Główny"){
   bool fresh;primary=new Mutex(true,"Local\\NY_World_Forge_Main",out fresh);
   if(!fresh){MessageBox.Show("Główne okno jest już otwarte. Użyj przycisku Nowe okno.","World Forge");Shown+=(s,e)=>Close();done=true;return;}
  }
  Text+="  ·  "+project;
  Shown+=Open;
  FormClosing+=ClosingEditor;
 }
 Mutex primary;
 async void Open(object sender,EventArgs args){
  try{
   var env=await CoreWebView2Environment.CreateAsync(null,User("WebView"));
   await view.EnsureCoreWebView2Async(env);
   var web=view.CoreWebView2;
   web.Settings.AreDevToolsEnabled=false;web.Settings.AreHostObjectsAllowed=false;
   web.Settings.IsStatusBarEnabled=false;
   web.NavigationStarting+=(s,e)=>e.Cancel=!e.Uri.StartsWith(Origin);
   web.NewWindowRequested+=(s,e)=>e.Handled=true;
   web.AddWebResourceRequestedFilter("*",CoreWebView2WebResourceContext.All);
   web.WebResourceRequested+=Resource;
   web.DownloadStarting+=(s,e)=>{
    if(Program.Test){e.Cancel=true;return;}
    using(var dialog=new SaveFileDialog{FileName=Path.GetFileName(e.ResultFilePath),Filter="Plik|*.*"}){
     if(dialog.ShowDialog(this)!=DialogResult.OK){e.Cancel=true;return;}
     e.ResultFilePath=dialog.FileName;e.Handled=true;
    }
   };
   web.ProcessFailed+=(s,e)=>{status.Text="WebView: "+e.ProcessFailedKind;if(e.ProcessFailedKind==CoreWebView2ProcessFailedKind.RenderProcessExited)web.Reload();};
   web.NavigationCompleted+=Ready;
   web.Navigate(Origin);
  }catch(Exception e){Program.Fail(e);done=true;Close();}
 }
 async void Ready(object sender,CoreWebView2NavigationCompletedEventArgs args){
  try{
   for(int j=0;j<120;j++){
    await Task.Delay(250);
    if(IsDisposed)return;
    if(await view.ExecuteScriptAsync("document.getElementById('loading')?.hidden===true")=="true")break;
   }
   var report=await view.ExecuteScriptAsync("(()=>[ids.length,lev.length,V[4284].name,!!window.forgeGPU,issues.filter(x=>x.type==='E').length])()");
   status.Text=(report.Contains("true")?"WebGL 2":"Canvas")+"   •   BAR  /  1207 p.n.e.";
   if(!Program.Test)return;
   File.WriteAllText(User("result.txt"),report);
   if(!report.StartsWith("[7014,563"))throw new Exception(report);
   await view.ExecuteScriptAsync("window.testResult='waiting';(async()=>{try{await save();let s=await (await get('saved')).json();let r=await fetch('export',{method:'POST',body:JSON.stringify({project:P,states:S,rows:values(V),issues})});let b=await r.arrayBuffer();window.testResult=[s.projects.length,r.status,b.byteLength,new Uint8Array(b)[0]]}catch(e){window.testResult=String(e)}})()");
   for(int j=0;j<100;j++){
    await Task.Delay(250);string test=await view.ExecuteScriptAsync("window.testResult");if(test.Contains("waiting"))continue;
    File.AppendAllText(User("result.txt"),"\n"+test);
    if(!test.StartsWith("[1,200,"))throw new Exception(test);
    using(var file=File.Create(User("preview.png")))await view.CoreWebView2.CapturePreviewAsync(CoreWebView2CapturePreviewImageFormat.Png,file);
    await view.ExecuteScriptAsync("window.nfReady=false; ForgeNames.toggle().then(()=>window.nfReady=true)");
    for(int q=0;q<80;q++){await Task.Delay(150);if(await view.ExecuteScriptAsync("window.nfReady")=="true")break;}
    if(await view.ExecuteScriptAsync("document.querySelectorAll('.nfRow').length")!="25")throw new Exception("Name Forge catalog");
    using(var file=File.Create(User("names.png")))await view.CoreWebView2.CapturePreviewAsync(CoreWebView2CapturePreviewImageFormat.Png,file);
    await view.ExecuteScriptAsync("for(let key of ['generate','run'])document.querySelector('[data-nf='+key+']').click()");
    if(await view.ExecuteScriptAsync("document.querySelectorAll('#nf-out tbody tr').length>0")!="true")throw new Exception("Name Forge draw");
    File.AppendAllText(User("result.txt"),"\nName Forge OK");
    await view.ExecuteScriptAsync("document.getElementById('cfTab').click()");
      await Task.Delay(750);
      if(await view.ExecuteScriptAsync("document.querySelectorAll('.cfRow').length>0")!="true")throw new Exception("Character Forge");
      using(var file=File.Create(User("characters.png")))await view.CoreWebView2.CapturePreviewAsync(CoreWebView2CapturePreviewImageFormat.Png,file);
      File.AppendAllText(User("result.txt"),"\nCharacter Forge OK");
      done=true;Close();return;
   }
   throw new Exception("Test timeout");
  }catch(Exception e){Program.Fail(e);done=true;Close();}
 }
 void Store(string text){
  var obj=Json().Deserialize<Dictionary<string,object>>(text);
  if(!obj.ContainsKey("projects")||!obj.ContainsKey("scene"))throw new Exception("Brak scenariuszy");
  if(File.Exists(save)&&File.ReadAllText(save)==text)return;
  string tmp=save+".tmp";
  File.WriteAllText(tmp,text,new UTF8Encoding(false));
  if(File.Exists(save)){
   File.Replace(tmp,save,Path.Combine(dir,"backup-"+DateTime.Now.ToString("yyyyMMdd-HHmmss-fffffff")+".json"));
   var old=Directory.GetFiles(dir,"backup-*.json");Array.Sort(old);
   for(int i=0;i<old.Length-30;i++)File.Delete(old[i]);
  }else File.Move(tmp,save);
 }
 async void ClosingEditor(object s,FormClosingEventArgs e){
  if(done||view.CoreWebView2==null)return;
  e.Cancel=true;
  try{
   string raw=await view.ExecuteScriptAsync("typeof projects!='undefined'?{projects,scene}:null");
   if(raw!="null")Store(raw);
  }catch(Exception x){if(MessageBox.Show(x.Message+"\nZamknąć bez zapisu?","World Forge",MessageBoxButtons.YesNo)!=DialogResult.Yes)return;}
  done=true;Close();
 }
 static byte[] Worker(string action,string body){
  var id=Guid.NewGuid().ToString("N");
  var input=User(id+".json");var output=User(id+".out");
  try{
   File.WriteAllText(input,body,new UTF8Encoding(false));
   var info=new ProcessStartInfo(FileAt("py\\python.exe"),"\""+FileAt("worker.py")+"\" "+action+" \""+input+"\" \""+output+"\""){UseShellExecute=false,CreateNoWindow=true,WorkingDirectory=Program.Files,RedirectStandardError=true};
   using(var p=Process.Start(info)){
    string error=p.StandardError.ReadToEnd();p.WaitForExit();
    if(p.ExitCode!=0)throw new Exception(error);
   }
   if(Program.Test && action=="export")File.Copy(output,User("verify.zip"),true); return File.ReadAllBytes(output);
  }finally{if(File.Exists(input))File.Delete(input);if(File.Exists(output))File.Delete(output);}
 }
 async void Resource(object s,CoreWebView2WebResourceRequestedEventArgs e){
  var delay=e.GetDeferral();
  var env=view.CoreWebView2.Environment;
  try{
   var req=e.Request;var key=new Uri(req.Uri).AbsolutePath.TrimStart('/');
   if(!req.Uri.StartsWith(Origin)||key.Contains("/")||key.Contains("\\"))throw new Exception("Offline");
   byte[] data;string mime="application/json",more="";
   if(req.Method=="POST"){
    string body;using(var r=new StreamReader(req.Content))body=r.ReadToEnd();
    if(key=="save"){Store(body);data=Encoding.UTF8.GetBytes("{}");}
    else if(key=="check"||key=="export"){
     data=await Task.Run(()=>Worker(key,body));
     if(key=="export")mime="application/zip";
    }else throw new Exception(key);
   }else if(key=="saved")data=File.Exists(save)?File.ReadAllBytes(save):Encoding.UTF8.GetBytes("{}");
   else{
    if(key=="")key="index.html";
    if(!File.Exists(FileAt("ui\\"+key))){e.Response=env.CreateWebResourceResponse(null,404,"Missing","");return;}
    data=File.ReadAllBytes(FileAt("ui\\"+key));
    if(key.EndsWith(".js"))mime="text/javascript; charset=utf-8";
    else if(key.EndsWith(".css"))mime="text/css";
    else if(key.EndsWith(".html"))mime="text/html; charset=utf-8";
    else if(key.EndsWith(".png"))mime="image/png";
    else{mime="application/octet-stream";using(var m=new MemoryStream())using(var zip=new GZipStream(new MemoryStream(data),CompressionMode.Decompress)){zip.CopyTo(m);data=m.ToArray();}}
   }
   e.Response=env.CreateWebResourceResponse(new MemoryStream(data),200,"OK","Content-Type: "+mime+"\r\nCache-Control: no-store\r\nContent-Security-Policy: default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'"+more);
  }catch(Exception x){
   e.Response=env.CreateWebResourceResponse(new MemoryStream(Encoding.UTF8.GetBytes(x.Message)),400,"Error","Content-Type: text/plain");
   if(Program.Test)File.AppendAllText(User("error.log"),x.ToString());
  }finally{delay.Complete();}
 }
}
