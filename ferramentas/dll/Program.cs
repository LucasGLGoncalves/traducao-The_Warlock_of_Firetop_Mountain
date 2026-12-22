// Troca textos fixos em Assembly-CSharp.dll.
// uso: dll <original> <saida> <pasta Managed> <codigo.txt> <palavras.txt>  |  dll <original> list <pasta Managed>
using System;using System.IO;using System.Linq;using System.Collections.Generic;using Mono.Cecil;using Mono.Cecil.Cil;
var r=new DefaultAssemblyResolver();r.AddSearchDirectory(args[2]);
var a=AssemblyDefinition.ReadAssembly(args[0],new ReaderParameters{AssemblyResolver=r});var mod=a.MainModule;
if(args[1]=="list"){ // lista: classe, metodo, texto
 foreach(var t in mod.GetTypes())foreach(var m in t.Methods)if(m.HasBody)foreach(var i in m.Body.Instructions)if(i.OpCode==OpCodes.Ldstr)Console.WriteLine(t.FullName.Split('/')[0]+"\t"+m.Name+"\t"+((string)i.Operand).Replace("\n","\\n"));return;}
string U(string s)=>s.Replace("\\n","\n");
var map=new Dictionary<(string,string),string>();
foreach(var l in File.ReadAllLines(args[3])){if(l==""||l.StartsWith("##"))continue;var p=l.Split('|');if(p.Length!=3)throw new Exception(l);map.Add((p[0],U(p[1])),U(p[2]));}
var used=new Dictionary<(string,string),int>();
foreach(var t in mod.GetTypes()){var top=t.FullName.Split('/')[0];foreach(var m in t.Methods)if(m.HasBody)foreach(var i in m.Body.Instructions)if(i.OpCode==OpCodes.Ldstr){
 var k=(top,(string)i.Operand);if(!map.TryGetValue(k,out var v))continue;
 // literais que alimentam log/debug, chaves ou nomes de objeto ficam como estao
 var n=i.Next;bool key=n!=null&&(n.OpCode==OpCodes.Call||n.OpCode==OpCodes.Callvirt)&&n.Operand is MethodReference mr&&(mr.Name is "stringForKey" or "FindComponent" or "Find" or "Contains" or "ContainsKey" or "get_Item" or "Log" or "op_Equality" or "inventoryItemQuantity" or "SectionContainsFilter");
 if(key){Console.WriteLine("PULADO chave "+k+" em "+m.Name);continue;}
 i.Operand=v;used[k]=used.GetValueOrDefault(k)+1;}}
foreach(var k in map.Keys)if(!used.ContainsKey(k))Console.WriteLine("NAO ACHADO "+k);
// O jogo monta direcoes e nomes de indices em ingles; este metodo os troca na hora de exibir.
var bt=mod.GetType("BBTextBuilder");var str=mod.TypeSystem.String;
var rep=new MethodReference("Replace",str,str){HasThis=true};rep.Parameters.Add(new ParameterDefinition(str));rep.Parameters.Add(new ParameterDefinition(str));
var pt=new MethodDefinition("PT_BR",MethodAttributes.Public|MethodAttributes.Static|MethodAttributes.HideBySig,str);pt.Parameters.Add(new ParameterDefinition("s",ParameterAttributes.None,str));
var il=pt.Body.GetILProcessor();il.Append(il.Create(OpCodes.Ldarg_0));
var pairs=File.ReadAllLines(args[4]).Where(l=>l.Contains("|")).Select(l=>l.Split("|")).Select(p=>(p[0],p[1])).ToArray();
foreach(var (x,y) in pairs){il.Append(il.Create(OpCodes.Ldstr,x));il.Append(il.Create(OpCodes.Ldstr,y));il.Append(il.Create(OpCodes.Callvirt,rep));}
il.Append(il.Create(OpCodes.Ret));bt.Methods.Add(pt);
var hc=bt.Methods.Single(m=>m.Name=="handleCompassDir");var hl=hc.Body.GetILProcessor();int c=0;
foreach(var i in hc.Body.Instructions.ToList())if(i.Operand is MethodReference q&&q.Name=="Append"&&q.Parameters.Count==1&&q.Parameters[0].ParameterType.FullName=="System.String"){hl.InsertBefore(i,hl.Create(OpCodes.Call,pt));c++;}
Console.WriteLine("bussola: "+c+" pontos");
var ob=mod.GetType("OptionButton");c=0;
foreach(var name in new[]{"StatRoll","ModRoll"}){var m=ob.Methods.Single(z=>z.Name==name);var l=m.Body.GetILProcessor();
 foreach(var i in m.Body.Instructions.ToList())if(i.Operand is MethodReference q&&q.Name=="set_text"){l.InsertBefore(i,l.Create(OpCodes.Call,pt));c++;}}
Console.WriteLine("rolagens: "+c+" pontos");
a.Write(args[1]);var b=AssemblyDefinition.ReadAssembly(args[1]);
Console.WriteLine($"tipos {mod.GetTypes().Count()}=={b.MainModule.GetTypes().Count()} runtime {b.MainModule.RuntimeVersion}");
