// Person cut-out from footage with macOS Vision (type behind a speaker, head tracking). macOS only.
//   swiftc -O person_matte.swift -o person_matte && ./person_matte in.mov 12.0 15.5 out.gray
// Writes one raw 8-bit 1920x1080 mask per frame. Use it in ffmpeg:
//   ffmpeg -ss 12.0 -t 3.5 -i in.mov -f rawvideo -pix_fmt gray -s 1920x1080 -r <fps> -i out.gray -filter_complex "[0:v]scale=1920:1080[v];[v][1:v]alphamerge" -c:v prores_ks -profile:v 4444 cut.mov
// Hair and glasses come out clean; paper, chair arms and shelves can leave false blobs, so check stills.
import AVFoundation; import Vision; import CoreImage; import Foundation
let a=CommandLine.arguments; let t0=Double(a[2])!,t1=Double(a[3])!
let asset=AVURLAsset(url:URL(fileURLWithPath:a[1])); let tr=asset.tracks(withMediaType:.video)[0]
let r=try! AVAssetReader(asset:asset); r.timeRange=CMTimeRange(start:CMTime(seconds:t0,preferredTimescale:50000),end:CMTime(seconds:t1,preferredTimescale:50000))
let o=AVAssetReaderTrackOutput(track:tr,outputSettings:[kCVPixelBufferPixelFormatTypeKey as String:kCVPixelFormatType_32BGRA]); r.add(o); r.startReading()
let req=VNGeneratePersonSegmentationRequest(); req.qualityLevel = .accurate; req.outputPixelFormat=kCVPixelFormatType_OneComponent8
let ctx=CIContext(); FileManager.default.createFile(atPath:a[4],contents:nil); let h=FileHandle(forWritingAtPath:a[4])!
let seq=VNSequenceRequestHandler(); var n=0
while let s=o.copyNextSampleBuffer(), let pb=CMSampleBufferGetImageBuffer(s) { autoreleasepool{
  try! seq.perform([req],on:pb); let m=req.results!.first!.pixelBuffer
  var ci=CIImage(cvPixelBuffer:m); ci=ci.transformed(by:CGAffineTransform(scaleX:1920/ci.extent.width,y:1080/ci.extent.height))
  var buf=[UInt8](repeating:0,count:1920*1080)
  ctx.render(ci,toBitmap:&buf,rowBytes:1920,bounds:CGRect(x:0,y:0,width:1920,height:1080),format:.R8,colorSpace:nil)
  h.write(Data(buf)); n+=1 } }
print(n,"frames")
