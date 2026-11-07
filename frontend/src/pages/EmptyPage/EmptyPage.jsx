import SiteHeader from "../../components/SiteHeader/SiteHeader";

function EmptyPage(){
    return(
        <>
        <SiteHeader user={null} />
        <main></main>
        </>
    )
}

export default EmptyPage;