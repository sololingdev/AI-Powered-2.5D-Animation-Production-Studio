"""MCP over stdio. Only explicitly enabled remote profiles become tools."""
import sys,os,asyncio,json
from .screenplay import screenplay
from .director import plan,classify
from .providers import invoke,profiles
def serve():
    from mcp.server.fastmcp import FastMCP
    server=FastMCP('May Studio',log_level='ERROR')
    @server.tool()
    def verify_character(film:dict,book:dict,pins:dict|None=None)->dict:
        """Validate the actual film against its approved character revisions."""
        from .vault import operations
        return operations(dict(op='verify',film=film,book=book,pins=pins))
    @server.tool()
    def analyze_script(text:str)->dict:
        """Create a locked film from Vietnamese text."""
        return screenplay(text)
    @server.tool()
    def analyze_emotion(text:str)->str:
        """Classify a Vietnamese line."""
        return classify(text)
    @server.tool()
    def create_character(name:str)->dict:
        """Create a reproducible character profile."""
        from .registry import make
        k,r=make(name);return {k:r}
    @server.tool()
    def check_quality(film:dict)->dict:
        """Validate film data and identity locks."""
        from .series import inspect_film
        cfg=plan(film);return dict(frames=cfg['frames'],seconds=cfg['seconds'],warnings=inspect_film(cfg))
    @server.tool()
    def render_series(text:str,title:str='Mây',produce:bool=False,records:dict|None=None)->dict:
        """Create a series with locked profiles. Set produce=true for draft MP4s."""
        import uuid
        from .director import ROOT
        from .series import write_series,run_series
        if len(text)>16000:raise ValueError('Bản thảo quá dài')
        dest=ROOT/'exports'/('mcp-'+uuid.uuid4().hex)
        m=write_series(text,dest,title,records)
        return dict(manifest=str(m),report=run_series(m,dest/'videos','draft',notify=lambda _:None) if produce else {})
    @server.tool()
    def render_episode(text:str,preview:bool=True)->str:
        """Render a screenplay at draft quality and return local output folder."""
        import may,tempfile
        from .director import dump
        from pathlib import Path
        if len(text)>12000:raise ValueError('Kịch bản quá dài')
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'film.json';dump(f,screenplay(text))
            return str(may.pipeline(f,'preview' if preview else 'render','draft',notify=lambda _:None))
    def expose(p):
        def call(payload:dict)->dict:
            """Call an explicitly enabled JSON endpoint."""
            return {'result':invoke(p,payload)}
        return call
    for key,p in profiles().items():
        if key in os.getenv('MAY_MCP_TOOLS','').split(',') and p['mode']!='tts':
            server.add_tool(expose(p),name='api_'+key)
    server.run(transport='stdio')
async def client(name=None,payload=None,params=None):
    from mcp import ClientSession,StdioServerParameters
    from mcp.client.stdio import stdio_client
    opts=params or dict(command=sys.executable,args=['-m','studio.bridge'])
    async with stdio_client(StdioServerParameters(**opts)) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            if not name:return [t.name for t in (await session.list_tools()).tools]
            r=await session.call_tool(name,payload or {})
            if r.isError:raise ValueError(r.content[0].text)
            if r.structuredContent is not None:return r.structuredContent
            values=[b.text for b in r.content]
            if name=='verify_character' and len(values)==1:return json.loads(values[0])
            return values
if __name__=='__main__':
    if len(sys.argv)==1:serve()
    else:
        a=sys.argv[1:];params=json.loads(open(a[2],encoding='utf8').read()) if len(a)>2 else None
        print(json.dumps(asyncio.run(client(None if a[0]=='list' else a[0],json.loads(a[1]) if len(a)>1 else {},params)),ensure_ascii=False))
